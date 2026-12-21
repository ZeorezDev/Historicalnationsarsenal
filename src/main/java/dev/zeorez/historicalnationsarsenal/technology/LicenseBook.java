package dev.zeorez.historicalnationsarsenal.technology;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import net.minecraft.server.MinecraftServer;
import java.time.LocalDate;
import java.util.*;
import com.google.gson.Gson;
import net.minecraft.nbt.*;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.server.level.ServerPlayer;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import static dev.zeorez.historicalnationsarsenal.technology.License.State.*;

public final class LicenseBook extends SavedData {
    private static final String NAME = "hna_licenses";
    private static final Gson JSON = new Gson();
    private final Map<UUID, License> deals = new LinkedHashMap<>();

    public static LicenseBook get(MinecraftServer s) {
        return s.overworld().getDataStorage().computeIfAbsent(root -> {
            var book = load(root);
            for (var l : List.copyOf(book.deals.values())) {
                if (l.state() != SETTLING) continue;
                try {
                    if (HncBridge.recorded(s, l)) {
                        book.put(l.change(ACTIVE, l.start()));
                        continue;
                    }
                } catch (RuntimeException | java.io.IOException ex) {
                    HistoricalNationsArsenal.LOGGER.error("HNC payment verification failed", ex);
                }
                HistoricalNationsArsenal.LOGGER.error("HNA settlement {} requires HNC ledger reconciliation", l.id());
            }
            return book;
        }, LicenseBook::new, NAME);
    }

    static LicenseBook load(CompoundTag root) {
        var book = new LicenseBook();
        for (Tag row : root.getList("deals", Tag.TAG_STRING)) {
            License l = JSON.fromJson(row.getAsString(), License.class);
            book.deals.put(l.id(), l);
        }
        return book;
    }

    @Override public CompoundTag save(CompoundTag root) {
        ListTag rows = new ListTag();
        deals.values().forEach(l -> rows.add(StringTag.valueOf(JSON.toJson(l))));
        root.put("deals", rows);
        return root;
    }

    public List<License> visible(UUID nation, long day) {
        return deals.values().stream().filter(l -> l.seller().equals(nation) || l.buyer().equals(nation))
                .filter(l -> l.state() == OFFER || l.state() == SETTLING || l.live(day)).toList();
    }

    boolean licensed(UUID buyer, String item, long day) {
        return deals.values().stream().anyMatch(l -> l.buyer().equals(buyer) && l.item().equals(item) && l.live(day));
    }

    private void put(License l) {
        deals.put(l.id(), l);
        setDirty();
    }

    private boolean valid(MinecraftServer s, License l) {
        return HnaConfig.LICENSES_ENABLED.get() && l.price() <= HnaConfig.MAX_LICENSE_PRICE.get()
                && l.currency().equals(HncBridge.terms(s, l.seller(), l.buyer()))
                && Technology.production(s, l.seller(), l.item()) == Technology.Access.DOMESTIC
                && Technology.production(s, l.buyer(), l.item()) == Technology.Access.UNLICENSED;
    }

    public boolean act(ServerPlayer p, String action, UUID target, String item, int price, int days, boolean revoke) {
        var s = p.server;
        var nation = HncBridge.playerNation(s, p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
        var date = HncBridge.historicalDate(s);
        if (nation == null || date.isEmpty() || !HncBridge.isNationLeader(s, nation, p.getUUID())) return false;
        long day = date.get().toEpochDay();
        if (action.equals("offer")) {
            String currency = HncBridge.terms(s, nation, target);
            if (currency == null || currency.isBlank() || item.isBlank() || price < 0 || days < 0 || days > 36500) return false;
            License offer = new License(UUID.randomUUID(), nation, target, item, price, currency, days, revoke, OFFER, 0);
            if (!valid(s, offer) || visible(nation, day).size() >= 128 || visible(target, day).size() >= 128
                    || visible(target, day).stream().anyMatch(l -> l.buyer().equals(target) && l.item().equals(item)
                    && (l.seller().equals(nation) || l.state() == SETTLING))) return false;
            put(offer);
            return true;
        }
        var l = deals.get(target);
        if (l == null) return false;
        if (action.equals("close") && l.canClose(nation)) {
            put(l.change(CLOSED, day));
            return true;
        }
        if (!action.equals("accept") || l.state() != OFFER || !l.buyer().equals(nation) || !valid(s, l)
                || visible(nation, day).stream().anyMatch(other -> other.state() == SETTLING
                && other.buyer().equals(nation) && other.item().equals(l.item()))) return false;
        var pending = l.change(SETTLING, day);
        if (l.price() > 0) {
            // Persist the intent first. An interrupted payment is never automatically replayed.
            put(pending);
            var storage = s.overworld().getDataStorage();
            storage.save();
            try {
                if (!load(storage.readTagFromDisk(NAME, 0).getCompound("data")).deals.containsValue(pending))
                    throw new IllegalStateException("Payment intent missing");
                if (!HncBridge.pay(s, p.getUUID(), pending)) {
                    put(l);
                    return false;
                }
                storage.save();
                if (!HncBridge.recorded(s, pending)) throw new IllegalStateException("HNC payment not confirmed");
            } catch (RuntimeException | LinkageError | java.io.IOException ex) {
                HistoricalNationsArsenal.LOGGER.error("HNA settlement {} held for review", l.id(), ex);
                return false;
            }
        }
        put(pending.change(ACTIVE, day));
        if (l.price() > 0) s.overworld().getDataStorage().save();
        return true;
    }
}
