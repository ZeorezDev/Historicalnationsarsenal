package dev.zeorez.historicalnationsarsenal.country;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.*;

/**
 * Equipment profile chosen by each HNC nation, keyed by the HNC Nation UUID. This stores equipment
 * preference only; nation identity, membership and authority stay in Historical Nations Core.
 */
public final class NationEquipmentProfiles extends SavedData {
    private static final String NAME = "historical_nations_arsenal_profiles";
    private static final int AUDIT_LIMIT = 200;

    public record Entry(String profile, UUID setBy, long setAtMillis, String historicalDate) {}
    public record AuditEntry(UUID nation, String from, String to, UUID actor, long atMillis, String historicalDate) {}

    private final Map<UUID, Entry> byNation = new HashMap<>();
    private final Deque<AuditEntry> audit = new ArrayDeque<>();

    public static NationEquipmentProfiles get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(NationEquipmentProfiles::load, NationEquipmentProfiles::new, NAME);
    }

    public Optional<Entry> get(UUID nation) { return Optional.ofNullable(byNation.get(nation)); }

    public void set(UUID nation, String profile, UUID actor, String historicalDate) {
        long now = System.currentTimeMillis();
        Entry old = byNation.put(nation, new Entry(profile, actor, now, historicalDate));
        audit.addFirst(new AuditEntry(nation, old == null ? "" : old.profile(), profile, actor, now, historicalDate));
        while (audit.size() > AUDIT_LIMIT) audit.removeLast();
        setDirty();
    }

    public List<AuditEntry> audit() { return List.copyOf(audit); }

    @Override
    public CompoundTag save(CompoundTag tag) {
        ListTag list = new ListTag();
        byNation.forEach((nation, e) -> {
            CompoundTag t = new CompoundTag();
            t.putUUID("nation", nation);
            t.putString("profile", e.profile());
            if (e.setBy() != null) t.putUUID("by", e.setBy());
            t.putLong("at", e.setAtMillis());
            t.putString("date", e.historicalDate());
            list.add(t);
        });
        tag.put("nations", list);
        ListTag log = new ListTag();
        for (AuditEntry a : audit) {
            CompoundTag t = new CompoundTag();
            t.putUUID("nation", a.nation());
            t.putString("from", a.from());
            t.putString("to", a.to());
            if (a.actor() != null) t.putUUID("actor", a.actor());
            t.putLong("at", a.atMillis());
            t.putString("date", a.historicalDate());
            log.add(t);
        }
        tag.put("audit", log);
        tag.putInt("format", 1);
        return tag;
    }

    private static NationEquipmentProfiles load(CompoundTag tag) {
        NationEquipmentProfiles d = new NationEquipmentProfiles();
        for (Tag raw : tag.getList("nations", Tag.TAG_COMPOUND)) {
            CompoundTag t = (CompoundTag) raw;
            d.byNation.put(t.getUUID("nation"), new Entry(t.getString("profile"),
                    t.hasUUID("by") ? t.getUUID("by") : null, t.getLong("at"), t.getString("date")));
        }
        for (Tag raw : tag.getList("audit", Tag.TAG_COMPOUND)) {
            CompoundTag t = (CompoundTag) raw;
            d.audit.addLast(new AuditEntry(t.getUUID("nation"), t.getString("from"), t.getString("to"),
                    t.hasUUID("actor") ? t.getUUID("actor") : null, t.getLong("at"), t.getString("date")));
        }
        return d;
    }
}
