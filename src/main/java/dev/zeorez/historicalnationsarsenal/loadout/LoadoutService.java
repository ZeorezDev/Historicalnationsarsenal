package dev.zeorez.historicalnationsarsenal.loadout;

import dev.zeorez.historicalnationsarsenal.country.Commonwealth;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.compat.recruits.RecruitsCompat;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.country.HistoricalDates;
import dev.zeorez.historicalnationsarsenal.country.NationEquipmentProfiles;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.*;

/**
 * Dresses and arms existing Recruits soldiers from a loadout definition.
 *
 * <ul>
 *   <li>Only Recruits' own soldiers; nothing is spawned, converted or re-owned, and entity UUIDs are untouched.</li>
 *   <li>Who: the soldier's owner, or (with HNC) a citizen of the soldier's nation whom HNC's MilitaryAuthority lets
 *       command that nation's military. Soldiers of another nation can never be equipped. Without HNC, only the owner.</li>
 *   <li>With HNC the loadout must belong to the nation's selected equipment profile.</li>
 *   <li>Never free: every item comes out of the applier's own inventory (creative players excepted when configured).
 *       Pieces the soldier already wears are not taken twice; supplies are only topped up.</li>
 *   <li>Replaced equipment goes into the soldier's own backpack (dropped at its feet if full): nothing changes owner.</li>
 * </ul>
 */
public final class LoadoutService {
    private LoadoutService() {}

    public record Outcome(boolean ok, Component message) {
        static Outcome fail(String key, Object... args) { return new Outcome(false, Component.translatable(key, args)); }
    }

    /** Checks that {@code actor} may put {@code loadout} on {@code soldier}. Empty means allowed. */
    public static Optional<Outcome> authorize(ServerPlayer actor, LivingEntity soldier, Loadout loadout) {
        if (!RecruitsCompat.present()) return Optional.of(Outcome.fail("hna.loadout.err.no_recruits"));
        if (!RecruitsCompat.isSoldier(soldier) || !soldier.isAlive()) return Optional.of(Outcome.fail("hna.loadout.err.not_soldier"));
        var server = actor.server;
        boolean admin = actor.hasPermissions(3);
        UUID owner = RecruitsCompat.owner(soldier).orElse(null);
        boolean isOwner = actor.getUUID().equals(owner);
        if (HncBridge.available()) {
            Optional<UUID> nation = HncBridge.entityNation(soldier);
            if (Commonwealth.strict(loadout.definition().country()) && (nation.isEmpty() || !HistoricalDates.fromHnc(server)))
                return Optional.of(Outcome.fail("hna.loadout.err.no_profile"));
            if (nation.isPresent()) {
                UUID actorNation = HncBridge.playerNation(server, actor.getUUID()).map(HncBridge.NationRef::id).orElse(null);
                if (!admin && !nation.get().equals(actorNation)) return Optional.of(Outcome.fail("hna.loadout.err.foreign"));
                if (!admin && !isOwner && !HncBridge.canCommandMilitary(server, nation.get(), actor.getUUID()))
                    return Optional.of(Outcome.fail("hna.loadout.err.no_authority"));
                String profile = NationEquipmentProfiles.get(server).get(nation.get()).map(NationEquipmentProfiles.Entry::profile).orElse(null);
                if (profile == null) return Optional.of(Outcome.fail("hna.loadout.err.no_profile"));
                if (!Commonwealth.canIssue(loadout.definition(), profile))
                    return Optional.of(Outcome.fail("hna.loadout.err.wrong_profile", Component.translatable("hna.country." + profile)));
            } else if (!admin && !isOwner) return Optional.of(Outcome.fail("hna.loadout.err.no_authority"));
        } else if (!admin && !isOwner) return Optional.of(Outcome.fail("hna.loadout.err.not_owner"));
        if ((Commonwealth.strict(loadout.definition().country()) || HnaConfig.LOADOUT_ENFORCE_DATES.get()) && !HistoricalDates.historicallyAvailable(server, loadout.definition()))
            return Optional.of(Outcome.fail("hna.loadout.err.not_yet", loadout.definition().availability().introduced().toString()));
        return Optional.empty();
    }

    /** Items the soldier still lacks for this loadout, by item, with counts. */
    static Map<Item, Integer> needs(LivingEntity soldier, Loadout loadout) {
        Map<Item, Integer> need = new LinkedHashMap<>();
        for (var e : loadout.slots().entrySet()) {
            Item item = item(e.getValue());
            if (item == null) continue;
            if (!soldier.getItemBySlot(e.getKey()).is(item)) need.merge(item, 1, Integer::sum);
        }
        for (Loadout.Supply s : loadout.supplies()) {
            Item item = item(s.id());
            if (item == null) continue;
            int have = RecruitsCompat.stored(soldier, item);
            if (have < s.count()) need.merge(item, s.count() - have, Integer::sum);
        }
        return need;
    }

    public static Outcome apply(ServerPlayer actor, LivingEntity soldier, Loadout loadout) {
        Optional<Outcome> denied = authorize(actor, soldier, loadout);
        if (denied.isPresent()) return denied.get();
        Map<Item, Integer> need = needs(soldier, loadout);
        if (need.isEmpty()) return new Outcome(true, Component.translatable("hna.loadout.already", Component.translatable(loadout.nameKey())));
        boolean free = !Commonwealth.strict(loadout.definition().country()) && actor.getAbilities().instabuild && HnaConfig.LOADOUT_CREATIVE_FREE.get();
        if (!free) {
            List<Component> missing = new ArrayList<>();
            for (var e : need.entrySet()) {
                int have = count(actor, e.getKey());
                if (have < e.getValue()) missing.add(Component.literal((e.getValue() - have) + "x ").append(e.getKey().getDescription()));
            }
            if (!missing.isEmpty()) {
                Component list = Component.empty();
                for (int i = 0; i < missing.size(); i++) list = list.copy().append(i == 0 ? Component.empty() : Component.literal(", ")).append(missing.get(i));
                return new Outcome(false, Component.translatable("hna.loadout.err.missing", list));
            }
        }
        // Worn pieces and weapons: one real stack each from the applier, keeping its durability and data.
        for (var e : loadout.slots().entrySet()) {
            Item item = item(e.getValue());
            if (item == null || soldier.getItemBySlot(e.getKey()).is(item)) continue;
            ItemStack piece = free ? new ItemStack(item) : take(actor, item, 1);
            ItemStack old = RecruitsCompat.equip(soldier, e.getKey(), piece);
            if (!old.isEmpty()) {
                ItemStack rest = RecruitsCompat.store(soldier, old);
                if (!rest.isEmpty()) soldier.spawnAtLocation(rest);
            }
        }
        for (Loadout.Supply s : loadout.supplies()) {
            Item item = item(s.id());
            if (item == null) continue;
            int missing = s.count() - RecruitsCompat.stored(soldier, item);
            while (missing > 0) {
                int n = Math.min(missing, item.getMaxStackSize());
                ItemStack batch = free ? new ItemStack(item, n) : take(actor, item, n);
                if (batch.isEmpty()) break;
                missing -= batch.getCount();
                ItemStack rest = RecruitsCompat.store(soldier, batch);
                if (!rest.isEmpty()) { if (!actor.getInventory().add(rest)) actor.drop(rest, false); break; }
            }
        }
        HistoricalNationsArsenal.LOGGER.info("[HNA loadout] {} applied {} to soldier {} (owner {}){}", actor.getGameProfile().getName(),
                loadout.id(), soldier.getUUID(), RecruitsCompat.owner(soldier).map(UUID::toString).orElse("-"), free ? " [creative]" : "");
        return new Outcome(true, Component.translatable("hna.loadout.applied", Component.translatable(loadout.nameKey()), soldier.getDisplayName()));
    }

    private static Item item(String id) {
        var r = HnaItems.all().get(id);
        return r == null || !r.isPresent() ? null : r.get();
    }

    private static int count(ServerPlayer p, Item item) {
        int n = 0;
        var inv = p.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) if (inv.getItem(i).is(item)) n += inv.getItem(i).getCount();
        return n;
    }

    /** Takes up to {@code n} of an item; a single piece keeps its own data (durability, magazine). */
    private static ItemStack take(ServerPlayer p, Item item, int n) {
        var inv = p.getInventory();
        ItemStack out = ItemStack.EMPTY;
        for (int i = 0; i < inv.getContainerSize() && (out.isEmpty() || out.getCount() < n); i++) {
            ItemStack s = inv.getItem(i);
            if (!s.is(item)) continue;
            if (out.isEmpty()) { out = s.split(Math.min(n, s.getCount())); continue; }
            if (!ItemStack.isSameItemSameTags(out, s)) continue;
            out.grow(s.split(Math.min(n - out.getCount(), s.getCount())).getCount());
        }
        inv.setChanged();
        return out;
    }
}
