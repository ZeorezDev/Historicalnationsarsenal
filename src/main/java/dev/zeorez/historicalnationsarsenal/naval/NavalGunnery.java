package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

import java.util.Optional;
import java.util.UUID;

/**
 * Naval gunnery: the fictional gun classes and the server rules for laying, firing and who may damage whom.
 * All numbers are abstract Minecraft gameplay values (blocks, ticks, hull points), not real-world ballistics.
 */
public final class NavalGunnery {
    private NavalGunnery() {}

    /**
     * Gun classes. reload in ticks, speed in blocks/tick, gravity in blocks/tick², blast is the explosion power used for
     * entity damage (never breaks blocks), hull is damage dealt to a vessel hit, scale drives every visual and audio
     * effect, traverse/elevate are degrees per tick.
     */
    public enum Kind {
        HEAVY(170, 3.4, .028, 3.2, 70, 2.8, 1.0, .55, .45, "cannon_large", 1.0f),
        MEDIUM(95, 3.1, .032, 2.4, 32, 1.8, .62, 1.1, .9, "cannon_large", 1.18f),
        SECONDARY(52, 2.9, .036, 1.8, 15, 1.15, .38, 2.4, 2.0, "cannon_medium", 1.0f),
        LIGHT(7, 3.3, .04, .5, 2, .35, .07, 6, 5, "cannon_medium", 1.75f);

        public final int reload;
        public final double speed, gravity, blast, hull, scale, shake, traverse, elevate;
        public final String sound;
        public final float pitch;

        Kind(int reload, double speed, double gravity, double blast, double hull, double scale, double shake,
             double traverse, double elevate, String sound, float pitch) {
            this.reload = reload; this.speed = speed; this.gravity = gravity; this.blast = blast; this.hull = hull;
            this.scale = scale; this.shake = shake; this.traverse = traverse; this.elevate = elevate; this.sound = sound; this.pitch = pitch;
        }

        public static Kind of(String s) {
            try { return valueOf(s.toUpperCase(java.util.Locale.ROOT)); } catch (IllegalArgumentException e) { return SECONDARY; }
        }
    }

    /** Muzzle of one barrel in the vessel's local frame for a given laying (bearing from the bow, elevation up). */
    public static Vec3 muzzleLocal(HullSpec.Gun g, int barrel, double bearingDeg, double elevDeg, double recoil) {
        double b = Math.toRadians(bearingDeg), e = Math.toRadians(elevDeg);
        double off = (barrel - (g.barrels() - 1) / 2.0) * g.spacing();
        double reach = g.length() - recoil;
        // barrel direction in the local frame: bearing turns from +Z toward +X (port), elevation lifts it
        double dx = Math.sin(b) * Math.cos(e), dy = Math.sin(e), dz = Math.cos(b) * Math.cos(e);
        // barrels sit side by side across the turret
        double sx = Math.cos(b), sz = -Math.sin(b);
        return new Vec3(g.x() + sx * off + dx * reach, g.y() + g.axis() + dy * reach, g.z() + sz * off + dz * reach);
    }

    public static Vec3 directionLocal(double bearingDeg, double elevDeg) {
        double b = Math.toRadians(bearingDeg), e = Math.toRadians(elevDeg);
        return new Vec3(Math.sin(b) * Math.cos(e), Math.sin(e), Math.cos(b) * Math.cos(e));
    }

    /** A world direction turned into the vessel's local frame by the pose's rotation only. */
    public static Vec3 toLocalDir(VesselPose p, Vec3 worldDir) {
        return p.toLocal(p.x + worldDir.x, p.y + worldDir.y, p.z + worldDir.z);
    }

    /** Hydraulic recoil offset (blocks) along the barrel axis at {@code ageTicks} since firing. */
    public static double recoil(HullSpec.Gun g, Kind k, double ageTicks) {
        if (ageTicks <= 0) return 0;
        double dur = 10 + 7 * k.scale;
        if (ageTicks >= dur) return 0;
        double peak = Math.min(g.length() * 0.42, 0.14 + 0.16 * k.scale);
        if (ageTicks < 1.8) return peak * (ageTicks / 1.8);
        return peak * Math.pow(1.0 - (ageTicks - 1.8) / (dur - 1.8), 1.6);
    }

    /**
     * Whether {@code shooter} may deal blast damage to nearby entities at {@code pos}. Blocks are never broken; with HNC
     * loaded, blasts only hurt entities inside an active HNC combat area so peacetime practice fire cannot grief.
     */
    public static boolean mayBlast(ServerLevel level, UUID shooter, net.minecraft.core.BlockPos pos) {
        String rule = NavalConfig.server(NavalConfig.VESSEL_COMBAT, "hnc");
        if (rule.equals("never")) return false;
        if (rule.equals("always")) return true;
        if (!HncBridge.available()) return NavalConfig.server(NavalConfig.COMBAT_WITHOUT_HNC, false);
        if (shooter == null) return false;
        return HncBridge.playerNation(level.getServer(), shooter)
                .map(n -> HncBridge.combatArea(level, pos, n.id()))
                .orElse(false);
    }

    /**
     * Whether {@code shooter} may damage {@code target}. HNC stays the only authority on war: with HNC loaded, a vessel
     * can only be damaged by its own crew or by a nation actively at war with its owner's nation (or inside an HNC
     * combat area). Without HNC the server config decides.
     */
    public static boolean mayDamage(ServerLevel level, UUID shooter, NavalVessel target) {
        if (shooter == null || "never".equals(NavalConfig.server(NavalConfig.VESSEL_COMBAT, "hnc"))) return false;
        var reg = VehicleOwnership.get(level.getServer());
        var entry = reg.entry(target.getUUID());
        if (entry.isEmpty()) return true; // unregistered wrecks and admin spawns
        UUID owner = entry.get().owner();
        if (owner.equals(shooter) || entry.get().drivers().contains(shooter)) return true;
        String rule = NavalConfig.server(NavalConfig.VESSEL_COMBAT, "hnc");
        if (rule.equals("always")) return true;
        if (rule.equals("never")) return false;
        if (!HncBridge.available()) return NavalConfig.server(NavalConfig.COMBAT_WITHOUT_HNC, false);
        Optional<UUID> a = HncBridge.playerNation(level.getServer(), shooter).map(n -> n.id());
        Optional<UUID> b = VehicleOwnership.side(level.getServer(), entry.get());
        if (a.isPresent() && b.isPresent() && HncBridge.activeEnemies(level.getServer(), a.get(), b.get())) return true;
        return a.isPresent() && HncBridge.combatArea(level, target.blockPosition(), a.get());
    }

    /** A local direction turned into the world by the pose's rotation only. */
    public static Vec3 toWorldDir(VesselPose p, Vec3 d) {
        Vec3 a = p.toWorld(d.x, d.y, d.z), o = p.toWorld(0, 0, 0);
        return a.subtract(o);
    }

    /** Clamp a desired bearing to the mount's arc and wrap to [-180, 180). */
    public static double clampBearing(HullSpec.Gun g, double bearing) {
        if (g.arcHalf() >= 180) return Mth.wrapDegrees(bearing);
        double rel = Mth.clamp(Mth.wrapDegrees(bearing - g.arcMid()), -g.arcHalf(), g.arcHalf());
        return Mth.wrapDegrees(g.arcMid() + rel);
    }

    static boolean canFire(ServerPlayer p, NavalVessel v) { return v.mayCommand(p); }
}
