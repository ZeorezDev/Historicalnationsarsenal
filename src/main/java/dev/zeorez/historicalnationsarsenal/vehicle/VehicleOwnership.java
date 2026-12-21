package dev.zeorez.historicalnationsarsenal.vehicle;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/**
 * Server-side register of who owns each Immersive Vehicles (MTS) vehicle, keyed by the vehicle's own persistent
 * uniqueUUID. MTS itself has keys and locks but no owner. Towns, nations, offices and wars are read from HNC on every
 * check; nothing here duplicates them. Stored in the overworld as data/hna_vehicles.dat.
 */
public final class VehicleOwnership extends SavedData {
    public enum Kind { PRIVATE, MUNICIPAL, STATE }

    /** owner is a player UUID (PRIVATE), an HNC town UUID (MUNICIPAL) or an HNC nation UUID (STATE). */
    public record Entry(Kind kind, UUID owner, Set<UUID> drivers, String vehicle, long registered) {
        public Entry withOwner(Kind k, UUID o) { return new Entry(k, o, new LinkedHashSet<>(), vehicle, registered); }
    }

    public static final int MAX_DRIVERS = 32;
    private static final String NAME = "hna_vehicles";
    private final Map<UUID, Entry> entries = new HashMap<>();

    public static VehicleOwnership get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(VehicleOwnership::load, VehicleOwnership::new, NAME);
    }

    public Map<UUID, Entry> view() { return java.util.Collections.unmodifiableMap(entries); }

    public Optional<Entry> entry(UUID vehicle) { return Optional.ofNullable(entries.get(vehicle)); }

    /** Registers a newly placed vehicle to the placing player. Existing registrations are never replaced. */
    public void registerPlaced(UUID vehicle, UUID player, String vehicleId, long gameTime) {
        if (entries.putIfAbsent(vehicle, new Entry(Kind.PRIVATE, player, new LinkedHashSet<>(), vehicleId, gameTime)) == null) setDirty();
    }

    public void put(UUID vehicle, Entry e) { entries.put(vehicle, e); setDirty(); }

    public void remove(UUID vehicle) { if (entries.remove(vehicle) != null) setDirty(); }

    /** Who may manage (transfer, set drivers): the private owner, the town's mayor or the nation's leader or high command. */
    public static boolean canManage(MinecraftServer server, Entry e, UUID player) {
        return switch (e.kind()) {
            case PRIVATE -> e.owner().equals(player);
            case MUNICIPAL -> HncBridge.town(server, e.owner()).map(t -> player.equals(t.mayor())).orElse(false);
            case STATE -> HncBridge.isNationLeader(server, e.owner(), player) || HncBridge.isHighCommand(server, e.owner(), player);
        };
    }

    /** Who may drive and use the vehicle: managers, listed drivers, a state vehicle's military commanders, enemies in war if enabled. */
    public static boolean canUse(MinecraftServer server, Entry e, UUID player) {
        if (e.drivers().contains(player) || canManage(server, e, player)) return true;
        if (e.kind() == Kind.STATE && HncBridge.canCommandMilitary(server, e.owner(), player)) return true;
        if (HnaConfig.VEHICLE_WAR_SEIZURE.get()) {
            UUID ownerSide = side(server, e).orElse(null);
            UUID actorSide = HncBridge.playerNation(server, player).map(HncBridge.NationRef::id)
                    .or(() -> HncBridge.playerTown(server, player).map(HncBridge.TownRef::id)).orElse(null);
            return HncBridge.atWar(server, actorSide, ownerSide);
        }
        return false;
    }

    /** The HNC nation (or independent town) a vehicle belongs to, as far as war is concerned. */
    public static Optional<UUID> side(MinecraftServer server, Entry e) {
        return switch (e.kind()) {
            case STATE -> Optional.of(e.owner());
            case MUNICIPAL -> HncBridge.townNation(server, e.owner()).map(HncBridge.NationRef::id).or(() -> Optional.of(e.owner()));
            case PRIVATE -> HncBridge.playerNation(server, e.owner()).map(HncBridge.NationRef::id)
                    .or(() -> HncBridge.playerTown(server, e.owner()).map(HncBridge.TownRef::id));
        };
    }

    public static String ownerName(MinecraftServer server, Entry e) {
        return switch (e.kind()) {
            case PRIVATE -> Optional.ofNullable(server.getProfileCache()).flatMap(c -> c.get(e.owner()))
                    .map(com.mojang.authlib.GameProfile::getName).orElse(e.owner().toString());
            case MUNICIPAL -> HncBridge.town(server, e.owner()).map(HncBridge.TownRef::name).orElse(e.owner().toString());
            case STATE -> HncBridge.nation(server, e.owner()).map(HncBridge.NationRef::name).orElse(e.owner().toString());
        };
    }

    // ------------------------------------------------------------------ persistence

    public static VehicleOwnership load(CompoundTag tag) {
        VehicleOwnership o = new VehicleOwnership();
        for (Tag t : tag.getList("Vehicles", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) t;
            Kind kind;
            try { kind = Kind.valueOf(c.getString("Kind")); } catch (IllegalArgumentException ex) { continue; }
            Set<UUID> drivers = new LinkedHashSet<>();
            for (Tag d : c.getList("Drivers", Tag.TAG_INT_ARRAY)) drivers.add(NbtUtils.loadUUID(d));
            o.entries.put(c.getUUID("Vehicle"), new Entry(kind, c.getUUID("Owner"), drivers, c.getString("Def"), c.getLong("Registered")));
        }
        return o;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        ListTag list = new ListTag();
        entries.forEach((id, e) -> {
            CompoundTag c = new CompoundTag();
            c.putUUID("Vehicle", id);
            c.putString("Kind", e.kind().name());
            c.putUUID("Owner", e.owner());
            c.putString("Def", e.vehicle());
            c.putLong("Registered", e.registered());
            ListTag d = new ListTag();
            e.drivers().forEach(u -> d.add(NbtUtils.createUUID(u)));
            c.put("Drivers", d);
            list.add(c);
        });
        tag.put("Vehicles", list);
        return tag;
    }
}
