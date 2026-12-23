package dev.zeorez.historicalnationsarsenal.naval.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalConfig;
import dev.zeorez.historicalnationsarsenal.naval.NavalGunnery;
import dev.zeorez.historicalnationsarsenal.naval.NavalPackets;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.naval.NavalShell;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.naval.VesselPose;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.Iterator;
import java.util.List;

/**
 * Client-only naval gunnery audiovisuals:
 * - Multi-layered volumetric-looking muzzle smoke, persistent drifting cordite billows and wispy veils (depth-sorted).
 * - Additive 3D axial muzzle-flash plumes, shock stars, impact fireballs and brief orange deck/water illumination.
 * - Towering 3D rising and collapsing water splash columns with spray droplets and expanding surface foam rings.
 * - Continuous ballistic projectile smoke trails.
 * - Trauma-based multi-frequency visual camera shake (stronger aboard the firing ship, configurable and disableable).
 * - Speed-of-sound distance-delayed gunfire reports blending close crack/boom into deep rolling distant thunder.
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, value = Dist.CLIENT)
public final class NavalEffects {
    private NavalEffects() {}

    private static final ResourceLocation ATLAS = ResourceLocation.fromNamespaceAndPath(
            HistoricalNationsArsenal.MODID, "textures/naval/fx_atlas.png");
    private static final ResourceLocation COLUMN = ResourceLocation.fromNamespaceAndPath(
            HistoricalNationsArsenal.MODID, "textures/naval/fx_column.png");

    private static final List<Puff> PUFFS = new ArrayList<>(2048);
    private static final List<Flash> FLASHES = new ArrayList<>(64);
    private static final List<Column> COLUMNS = new ArrayList<>(64);
    private static final List<DelayedSound> DELAYED_SOUNDS = new ArrayList<>(64);
    private static final RandomSource RNG = RandomSource.create();

    private static double trauma, prevTrauma, rumble, prevRumble, shakePhase;
    private static double peakRecordedShake;
    private static int activeSmokeCount;
    private static final java.lang.reflect.Method PLACE_CAMERA = net.minecraftforge.fml.util.ObfuscationReflectionHelper
            .findMethod(Camera.class, "m_90581_", Vec3.class);

    static final class Puff {
        double x, y, z, xo, yo, zo, vx, vy, vz, drag, gravity;
        float size0, size1, alpha, r, g, b, rot, rotVel;
        int row, col, age, maxAge, glowTicks;
        boolean additive, flat;
        double sortDist;

        void step() {
            xo = x; yo = y; zo = z;
            x += vx; y += vy; z += vz;
            vx *= drag; vy = vy * drag - gravity; vz *= drag;
            rot += rotVel;
            age++;
        }
    }

    static final class Flash {
        double x, y, z, dx, dy, dz;
        float length, width;
        int col, age, maxAge;
    }

    static final class Column {
        double x, y, z;
        float peakHeight, radius;
        int age, maxAge;
    }

    record DelayedSound(int ticksLeft, SoundEvent event, double x, double y, double z, float gain, float pitch) {}

    public static void clear() {
        PUFFS.clear();
        FLASHES.clear();
        COLUMNS.clear();
        DELAYED_SOUNDS.clear();
        trauma = prevTrauma = rumble = prevRumble = 0;
    }

    /** Exposed for automated verification tests. */
    public static int activePuffCount() { return PUFFS.size(); }
    public static int activeSmokeCount() { return activeSmokeCount; }
    public static int activeColumnCount() { return COLUMNS.size(); }
    public static double peakRecordedShake() { return peakRecordedShake; }
    public static double currentShake() { return trauma + rumble; }
    public static void resetMetrics() { peakRecordedShake = 0; }

    private static int maxPuffs() {
        return switch (NavalConfig.quality()) {
            case LOW -> 450;
            case MEDIUM -> 950;
            case HIGH -> 1900;
            case ULTRA -> 3200;
        };
    }

    private static double densityScale() {
        return switch (NavalConfig.quality()) {
            case LOW -> 0.45;
            case MEDIUM -> 0.75;
            case HIGH -> 1.0;
            case ULTRA -> 1.35;
        };
    }

    private static void addPuff(Puff p) {
        int cap = maxPuffs();
        if (PUFFS.size() >= cap) {
            // Evict the oldest non-additive wisp/smoke puff so fresh muzzle flashes never drop
            int victim = 0;
            for (int i = 0; i < Math.min(32, PUFFS.size()); i++) {
                if (!PUFFS.get(i).additive) { victim = i; break; }
            }
            PUFFS.remove(victim);
        }
        p.xo = p.x; p.yo = p.y; p.zo = p.z;
        PUFFS.add(p);
    }

    // ------------------------------------------------------------------ firing & impacts

    public static void onFire(int vesselId, int gunIndex, float bearing, float elevation) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) return;
        if (!(mc.level.getEntity(vesselId) instanceof NavalVessel v) || v.spec() == null) return;
        if (gunIndex < 0 || gunIndex >= v.spec().guns().size()) return;

        HullSpec.Gun gun = v.spec().guns().get(gunIndex);
        NavalGunnery.Kind k = NavalGunnery.Kind.of(gun.kind());
        v.applyGunRecoilImpulse(gunIndex, bearing);

        VesselPose pose = v.computePose(1f);
        Vec3 localDir = NavalGunnery.directionLocal(bearing, elevation).normalize();
        Vec3 dir = NavalGunnery.toWorldDir(pose, localDir).normalize();
        Vec3 right = new Vec3(dir.z, 0, -dir.x);
        if (right.lengthSqr() < 1e-4) right = new Vec3(1, 0, 0);
        else right = right.normalize();
        Vec3 up = right.cross(dir).normalize();

        double dist = mc.player.position().distanceTo(v.position());
        double maxDist = NavalConfig.EFFECT_DISTANCE.get() + k.scale * 96;
        double dens = densityScale();
        double sc = k.scale;

        Vec3 centerMuzzle = Vec3.ZERO;
        for (int b = 0; b < gun.barrels(); b++) {
            Vec3 ml = NavalGunnery.muzzleLocal(gun, b, bearing, elevation, 0);
            Vec3 mw = pose.toWorld(ml.x, ml.y, ml.z);
            centerMuzzle = centerMuzzle.add(mw);
            if (dist > maxDist) continue;

            // 1. Axial 3D muzzle flame spear + additive shock star + warm deck/water illumination wash
            Flash fl = new Flash();
            fl.x = mw.x; fl.y = mw.y; fl.z = mw.z;
            fl.dx = dir.x; fl.dy = dir.y; fl.dz = dir.z;
            fl.length = (float) (1.3 + 2.15 * sc);
            fl.width = (float) (0.42 + 0.68 * sc);
            fl.col = RNG.nextInt(4);
            fl.maxAge = sc > 1.5 ? 6 : sc > 0.8 ? 5 : 3;
            FLASHES.add(fl);

            Puff star = new Puff();
            star.x = mw.x + dir.x * 0.25; star.y = mw.y + dir.y * 0.25; star.z = mw.z + dir.z * 0.25;
            star.drag = 0.7;
            star.size0 = (float) (0.9 + 1.55 * sc);
            star.size1 = (float) (1.7 + 2.8 * sc);
            star.alpha = 0.98f;
            star.r = 1f; star.g = 0.93f; star.b = 0.72f;
            star.rot = RNG.nextFloat() * Mth.TWO_PI;
            star.row = 3; star.col = 2;
            star.maxAge = sc > 1.0 ? 5 : 3;
            star.additive = true;
            addPuff(star);

            if (sc >= 0.9) {
                // Brief warm orange light wash across the deck and water under the muzzle
                Puff glow = new Puff();
                glow.x = mw.x + dir.x * (0.8 * sc);
                glow.y = Math.max(v.getY() + 0.08, mw.y - 1.2 * sc);
                glow.z = mw.z + dir.z * (0.8 * sc);
                glow.drag = 0.5;
                glow.size0 = (float) (2.4 + 3.6 * sc);
                glow.size1 = (float) (3.8 + 5.2 * sc);
                glow.alpha = (float) Math.min(0.65, 0.24 + 0.14 * sc);
                glow.r = 1f; glow.g = 0.68f; glow.b = 0.28f;
                glow.row = 2; glow.col = RNG.nextInt(4);
                glow.maxAge = 5;
                glow.additive = true;
                glow.flat = true;
                addPuff(glow);
            }

            // 2. Fireball core puffs rolling out of the muzzle
            int fireCount = Math.max(1, (int) Math.round((2 + 3 * sc) * dens));
            for (int i = 0; i < fireCount; i++) {
                double f = (i + 0.3) / fireCount;
                Puff fb = new Puff();
                fb.x = mw.x + dir.x * (0.2 + f * 1.1 * sc);
                fb.y = mw.y + dir.y * (0.2 + f * 1.1 * sc);
                fb.z = mw.z + dir.z * (0.2 + f * 1.1 * sc);
                double spd = (0.18 + 0.35 * (1 - f)) * (0.7 + sc * 0.4);
                fb.vx = dir.x * spd + (RNG.nextDouble() - 0.5) * 0.08;
                fb.vy = dir.y * spd + (RNG.nextDouble() - 0.5) * 0.08;
                fb.vz = dir.z * spd + (RNG.nextDouble() - 0.5) * 0.08;
                fb.drag = 0.72;
                fb.size0 = (float) ((0.55 + 0.75 * sc) * (1.1 - 0.35 * f));
                fb.size1 = (float) ((1.25 + 1.65 * sc) * (1.1 - 0.25 * f));
                fb.alpha = 0.92f;
                fb.r = 1f; fb.g = 0.85f; fb.b = 0.55f;
                fb.rot = RNG.nextFloat() * Mth.TWO_PI;
                fb.rotVel = (RNG.nextFloat() - 0.5f) * 0.14f;
                fb.row = 2; fb.col = RNG.nextInt(4);
                fb.maxAge = 6 + RNG.nextInt(5);
                fb.additive = true;
                addPuff(fb);
            }

            // 3. Dense volumetric muzzle-jet smoke billows (lit from above in row 0, warm-glowing at birth)
            int billowCount = Math.max(2, (int) Math.round((7 + 11 * sc) * dens));
            for (int i = 0; i < billowCount; i++) {
                double f = i / (double) billowCount;
                Puff sm = new Puff();
                double spread = (0.12 + 0.32 * f) * sc;
                double rx = (RNG.nextDouble() - 0.5) * spread, ry = (RNG.nextDouble() - 0.5) * spread;
                Vec3 off = right.scale(rx).add(up.scale(ry));
                sm.x = mw.x + dir.x * (0.25 + f * 1.4 * sc) + off.x;
                sm.y = mw.y + dir.y * (0.25 + f * 1.4 * sc) + off.y;
                sm.z = mw.z + dir.z * (0.25 + f * 1.4 * sc) + off.z;
                double jet = (0.22 + 0.58 * f) * (0.65 + 0.42 * sc);
                sm.vx = dir.x * jet + off.x * 0.14 + (RNG.nextDouble() - 0.5) * 0.04 + 0.006;
                sm.vy = dir.y * jet + off.y * 0.12 + 0.012 + RNG.nextDouble() * 0.018;
                sm.vz = dir.z * jet + off.z * 0.14 + (RNG.nextDouble() - 0.5) * 0.04 + 0.004;
                sm.drag = 0.84 + 0.04 * RNG.nextDouble();
                sm.gravity = -0.0007; // hot propellant gas rises gently
                sm.size0 = (float) ((0.48 + 0.58 * sc) * (0.75 + 0.5 * f));
                sm.size1 = (float) ((1.75 + 2.35 * sc) * (0.85 + 0.55 * f));
                sm.alpha = (float) Math.min(0.92, 0.68 + 0.1 * sc);
                float shade = 0.78f + RNG.nextFloat() * 0.18f - (float) (0.08 * (1 - f));
                sm.r = shade * 1.01f; sm.g = shade * 0.99f; sm.b = shade * 0.95f;
                sm.rot = RNG.nextFloat() * Mth.TWO_PI;
                sm.rotVel = (RNG.nextFloat() - 0.5f) * 0.035f;
                sm.row = 0; sm.col = RNG.nextInt(4);
                sm.glowTicks = 8;
                sm.maxAge = (int) ((75 + 58 * sc) * (0.8 + 0.45 * RNG.nextDouble()));
                addPuff(sm);
            }

            // 4. Lateral muzzle-blast shock lobes (forms the iconic wide T-shaped naval broadside cloud)
            if (sc >= 0.8) {
                int sideCount = Math.max(2, (int) Math.round((4 + 5 * sc) * dens));
                for (int side = -1; side <= 1; side += 2) {
                    for (int i = 0; i < sideCount; i++) {
                        double f = (i + 0.5) / sideCount;
                        Puff lb = new Puff();
                        lb.x = mw.x + dir.x * (0.35 * sc) + right.x * (side * 0.25 * sc);
                        lb.y = mw.y + dir.y * (0.35 * sc);
                        lb.z = mw.z + dir.z * (0.35 * sc) + right.z * (side * 0.25 * sc);
                        double lat = (0.14 + 0.28 * f) * (0.6 + 0.45 * sc);
                        lb.vx = right.x * (side * lat) + dir.x * (0.08 * sc) + (RNG.nextDouble() - 0.5) * 0.03;
                        lb.vy = (RNG.nextDouble() - 0.35) * 0.06 + 0.008;
                        lb.vz = right.z * (side * lat) + dir.z * (0.08 * sc) + (RNG.nextDouble() - 0.5) * 0.03;
                        lb.drag = 0.85;
                        lb.gravity = -0.0005;
                        lb.size0 = (float) (0.45 + 0.5 * sc);
                        lb.size1 = (float) (1.5 + 1.9 * sc);
                        lb.alpha = 0.78f;
                        float sh = 0.82f + RNG.nextFloat() * 0.14f;
                        lb.r = sh; lb.g = sh * 0.99f; lb.b = sh * 0.96f;
                        lb.rot = RNG.nextFloat() * Mth.TWO_PI;
                        lb.rotVel = (RNG.nextFloat() - 0.5f) * 0.04f;
                        lb.row = 0; lb.col = RNG.nextInt(4);
                        lb.glowTicks = 6;
                        lb.maxAge = (int) ((65 + 48 * sc) * (0.8 + 0.4 * RNG.nextDouble()));
                        addPuff(lb);
                    }
                }
            }

            // 5. Lingering wispy cordite veil (row 1) that slowly disperses long after the dense core
            int wispCount = Math.max(1, (int) Math.round((4 + 6 * sc) * dens));
            for (int i = 0; i < wispCount; i++) {
                Puff wp = new Puff();
                double f = RNG.nextDouble();
                wp.x = mw.x + dir.x * (0.5 + f * 2.2 * sc) + (RNG.nextDouble() - 0.5) * sc;
                wp.y = mw.y + dir.y * (0.5 + f * 2.2 * sc) + (RNG.nextDouble() - 0.4) * sc * 0.6;
                wp.z = mw.z + dir.z * (0.5 + f * 2.2 * sc) + (RNG.nextDouble() - 0.5) * sc;
                wp.vx = dir.x * (0.08 + 0.18 * f) + 0.008 + (RNG.nextDouble() - 0.5) * 0.025;
                wp.vy = 0.008 + RNG.nextDouble() * 0.015;
                wp.vz = dir.z * (0.08 + 0.18 * f) + 0.005 + (RNG.nextDouble() - 0.5) * 0.025;
                wp.drag = 0.93;
                wp.gravity = -0.0003;
                wp.size0 = (float) (0.9 + 1.1 * sc);
                wp.size1 = (float) (2.8 + 3.6 * sc);
                wp.alpha = 0.44f;
                wp.r = 0.90f; wp.g = 0.91f; wp.b = 0.92f;
                wp.rot = RNG.nextFloat() * Mth.TWO_PI;
                wp.rotVel = (RNG.nextFloat() - 0.5f) * 0.018f;
                wp.row = 1; wp.col = RNG.nextInt(4);
                wp.maxAge = (int) ((110 + 75 * sc) * (0.85 + 0.35 * RNG.nextDouble()));
                addPuff(wp);
            }
        }
        centerMuzzle = centerMuzzle.scale(1.0 / Math.max(1, gun.barrels()));

        // 6. Over-water muzzle-blast concussion foam ring on the sea surface
        if (sc >= 1.0 && dist <= maxDist) {
            Vec3 blastAt = centerMuzzle.add(dir.scale(1.5 * sc));
            BlockPos bp = BlockPos.containing(blastAt.x, v.getY() - 0.3, blastAt.z);
            if (mc.level.getFluidState(bp).is(FluidTags.WATER)) {
                double wy = bp.getY() + mc.level.getFluidState(bp).getHeight(mc.level, bp) + 0.05;
                if (centerMuzzle.y - wy < 6.5 * sc) {
                    Puff ring = new Puff();
                    ring.x = blastAt.x; ring.y = wy; ring.z = blastAt.z;
                    ring.drag = 1.0;
                    ring.size0 = (float) (0.9 + 0.9 * sc);
                    ring.size1 = (float) (3.5 + 4.8 * sc);
                    ring.alpha = (float) Math.min(0.75, 0.30 + 0.16 * sc);
                    ring.r = 0.96f; ring.g = 0.98f; ring.b = 1f;
                    ring.rot = RNG.nextFloat() * Mth.TWO_PI;
                    ring.row = 3; ring.col = 3;
                    ring.maxAge = (int) (18 + 10 * sc);
                    ring.flat = true;
                    addPuff(ring);
                }
            }
        }

        // 7. Camera shake feedback (stronger aboard the firing ship, distance-based nearby)
        LocalPlayer lp = mc.player;
        boolean aboard = lp.getVehicle() == v || DeckPhysics.aboard(v, pose, lp, 3.2);
        double eyeDist = lp.getEyePosition().distanceTo(centerMuzzle);
        if (aboard) {
            addShake(k.shake * 1.15, k.shake * 0.85);
        } else {
            double reach = 75 + 65 * sc;
            if (eyeDist < reach) {
                double f = Math.pow(1.0 - eyeDist / reach, 1.6);
                addShake(k.shake * 0.9 * f, k.shake * 0.65 * f);
            }
        }

        // 8. Layered gunfire audio with speed-of-sound distance delay
        playGunReport(centerMuzzle, k, eyeDist, v.spec().length() > 60);
    }

    public static void onImpact(double x, double y, double z, byte type, byte kindOrd, float dx, float dy, float dz) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) return;
        NavalGunnery.Kind[] all = NavalGunnery.Kind.values();
        NavalGunnery.Kind k = all[Mth.clamp(kindOrd, 0, all.length - 1)];
        double sc = k.scale;
        double eyeDist = mc.player.getEyePosition().distanceTo(new Vec3(x, y, z));
        double maxDist = NavalConfig.EFFECT_DISTANCE.get() + sc * 96;
        double dens = densityScale();

        if (eyeDist <= maxDist) {
            if (type == NavalPackets.FxImpact.WATER) {
                // Tall 3D water splash geyser + radial spray droplets + expanding surface foam rings
                Column col = new Column();
                col.x = x; col.y = y; col.z = z;
                col.peakHeight = (float) (3.8 + 6.8 * sc);
                col.radius = (float) (0.48 + 0.78 * sc);
                col.maxAge = (int) (26 + 17 * sc);
                COLUMNS.add(col);

                for (int r = 0; r < 2; r++) {
                    Puff ring = new Puff();
                    ring.x = x; ring.y = y + 0.04 + r * 0.01; ring.z = z;
                    ring.drag = 1.0;
                    ring.size0 = (float) ((0.6 + 0.5 * sc) * (1 + r * 0.4));
                    ring.size1 = (float) ((2.6 + 3.4 * sc) * (1 + r * 0.55));
                    ring.alpha = r == 0 ? 0.88f : 0.58f;
                    ring.r = 0.96f; ring.g = 0.99f; ring.b = 1f;
                    ring.rot = RNG.nextFloat() * Mth.TWO_PI;
                    ring.row = 3; ring.col = 3;
                    ring.maxAge = (int) ((24 + 14 * sc) * (1 + r * 0.35));
                    ring.flat = true;
                    addPuff(ring);
                }

                int sprayCount = Math.max(4, (int) Math.round((10 + 16 * sc) * dens));
                for (int i = 0; i < sprayCount; i++) {
                    double ang = RNG.nextDouble() * Mth.TWO_PI;
                    double out = (0.05 + RNG.nextDouble() * 0.16) * (0.6 + 0.45 * sc);
                    Puff sp = new Puff();
                    sp.x = x + Math.cos(ang) * 0.25 * sc;
                    sp.y = y + 0.2 + RNG.nextDouble() * sc;
                    sp.z = z + Math.sin(ang) * 0.25 * sc;
                    sp.vx = Math.cos(ang) * out;
                    sp.vy = (0.18 + RNG.nextDouble() * 0.34) * (0.65 + 0.5 * sc);
                    sp.vz = Math.sin(ang) * out;
                    sp.drag = 0.95;
                    sp.gravity = 0.018;
                    sp.size0 = (float) (0.35 + 0.45 * sc);
                    sp.size1 = (float) (1.1 + 1.45 * sc);
                    sp.alpha = 0.85f;
                    sp.r = 0.96f; sp.g = 0.98f; sp.b = 1f;
                    sp.rot = RNG.nextFloat() * Mth.TWO_PI;
                    sp.rotVel = (RNG.nextFloat() - 0.5f) * 0.08f;
                    sp.row = 3; sp.col = i & 1;
                    sp.maxAge = (int) (22 + 14 * sc + RNG.nextInt(10));
                    addPuff(sp);
                }

                // Soft mist cloud hanging where the column collapses
                int mistCount = Math.max(2, (int) Math.round((3 + 4 * sc) * dens));
                for (int i = 0; i < mistCount; i++) {
                    Puff m = new Puff();
                    m.x = x + (RNG.nextDouble() - 0.5) * sc;
                    m.y = y + 0.4 + RNG.nextDouble() * 1.4 * sc;
                    m.z = z + (RNG.nextDouble() - 0.5) * sc;
                    m.vx = (RNG.nextDouble() - 0.5) * 0.04;
                    m.vy = 0.01 + RNG.nextDouble() * 0.02;
                    m.vz = (RNG.nextDouble() - 0.5) * 0.04;
                    m.drag = 0.94;
                    m.size0 = (float) (0.9 + 1.1 * sc);
                    m.size1 = (float) (2.4 + 3.0 * sc);
                    m.alpha = 0.42f;
                    m.r = 0.95f; m.g = 0.98f; m.b = 1f;
                    m.rot = RNG.nextFloat() * Mth.TWO_PI;
                    m.row = 1; m.col = RNG.nextInt(4);
                    m.maxAge = (int) (45 + 28 * sc);
                    addPuff(m);
                }
            } else {
                // Hull or land burst: bright fireball flash, temporary glow, dark expanding impact smoke & hot sparks
                boolean hull = type == NavalPackets.FxImpact.HULL;
                Puff star = new Puff();
                star.x = x; star.y = y + 0.15; star.z = z;
                star.drag = 0.6;
                star.size0 = (float) (1.0 + 1.6 * sc);
                star.size1 = (float) (2.2 + 3.2 * sc);
                star.alpha = 0.98f;
                star.r = 1f; star.g = 0.9f; star.b = 0.65f;
                star.rot = RNG.nextFloat() * Mth.TWO_PI;
                star.row = 3; star.col = 2;
                star.maxAge = 5;
                star.additive = true;
                addPuff(star);

                int fireCount = Math.max(2, (int) Math.round((4 + 5 * sc) * dens));
                for (int i = 0; i < fireCount; i++) {
                    Puff fb = new Puff();
                    fb.x = x + (RNG.nextDouble() - 0.5) * 0.5 * sc;
                    fb.y = y + 0.15 + RNG.nextDouble() * 0.4 * sc;
                    fb.z = z + (RNG.nextDouble() - 0.5) * 0.5 * sc;
                    fb.vx = (RNG.nextDouble() - 0.5) * 0.22 * sc;
                    fb.vy = (0.06 + RNG.nextDouble() * 0.2) * sc;
                    fb.vz = (RNG.nextDouble() - 0.5) * 0.22 * sc;
                    fb.drag = 0.76;
                    fb.size0 = (float) (0.65 + 0.85 * sc);
                    fb.size1 = (float) (1.5 + 2.2 * sc);
                    fb.alpha = 0.94f;
                    fb.r = 1f; fb.g = 0.82f; fb.b = 0.48f;
                    fb.rot = RNG.nextFloat() * Mth.TWO_PI;
                    fb.rotVel = (RNG.nextFloat() - 0.5f) * 0.12f;
                    fb.row = 2; fb.col = RNG.nextInt(4);
                    fb.maxAge = 8 + RNG.nextInt(7);
                    fb.additive = true;
                    addPuff(fb);
                }

                int smokeCount = Math.max(4, (int) Math.round((9 + 12 * sc) * dens));
                for (int i = 0; i < smokeCount; i++) {
                    double ang = RNG.nextDouble() * Mth.TWO_PI;
                    double spd = (0.06 + RNG.nextDouble() * 0.22) * (0.6 + 0.45 * sc);
                    Puff sm = new Puff();
                    sm.x = x + Math.cos(ang) * 0.25 * sc;
                    sm.y = y + 0.2 + RNG.nextDouble() * 0.4 * sc;
                    sm.z = z + Math.sin(ang) * 0.25 * sc;
                    sm.vx = Math.cos(ang) * spd;
                    sm.vy = 0.04 + RNG.nextDouble() * 0.16 * (0.7 + 0.35 * sc);
                    sm.vz = Math.sin(ang) * spd;
                    sm.drag = 0.88;
                    sm.gravity = -0.0008;
                    sm.size0 = (float) (0.55 + 0.7 * sc);
                    sm.size1 = (float) (2.0 + 2.7 * sc);
                    sm.alpha = 0.88f;
                    float dark = (hull ? 0.32f : 0.42f) + RNG.nextFloat() * 0.22f;
                    sm.r = dark * 1.04f; sm.g = dark; sm.b = dark * 0.94f;
                    sm.rot = RNG.nextFloat() * Mth.TWO_PI;
                    sm.rotVel = (RNG.nextFloat() - 0.5f) * 0.04f;
                    sm.row = 0; sm.col = RNG.nextInt(4);
                    sm.glowTicks = 9;
                    sm.maxAge = (int) ((75 + 55 * sc) * (0.8 + 0.4 * RNG.nextDouble()));
                    addPuff(sm);
                }
            }
        }

        // Impact camera shake & delayed sound
        double reach = 60 + 55 * sc;
        if (eyeDist < reach) {
            double f = Math.pow(1.0 - eyeDist / reach, 1.6);
            addShake(k.shake * 0.8 * f, k.shake * 0.55 * f);
        }
        SoundEvent snd = NavalRegistry.sound(type == NavalPackets.FxImpact.WATER ? "shell_splash" : "shell_impact");
        float pitch = (float) Mth.clamp(1.18 - 0.14 * sc + (RNG.nextFloat() - 0.5f) * 0.08, 0.65, 1.45);
        queueSound(snd, x, y, z, (float) (0.7 + 0.35 * sc), pitch, eyeDist);
    }

    /** Continuous smoke ribbon behind flying naval shells. */
    public static void onShellTick(NavalShell shell) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        NavalGunnery.Kind k = shell.kind();
        double maxDist = NavalConfig.EFFECT_DISTANCE.get() + 64;
        if (mc.player.distanceToSqr(shell) > maxDist * maxDist) return;
        Vec3 from = shell.position(), vel = shell.getDeltaMovement();
        int steps = k == NavalGunnery.Kind.LIGHT ? 1 : NavalConfig.quality() == NavalConfig.Quality.LOW ? 1 : 2;
        for (int i = 0; i < steps; i++) {
            double f = i / (double) steps;
            Puff tr = new Puff();
            tr.x = from.x + vel.x * f;
            tr.y = from.y + vel.y * f;
            tr.z = from.z + vel.z * f;
            tr.vx = (RNG.nextDouble() - 0.5) * 0.015;
            tr.vy = (RNG.nextDouble() - 0.4) * 0.015;
            tr.vz = (RNG.nextDouble() - 0.5) * 0.015;
            tr.drag = 0.92;
            tr.size0 = (float) (0.12 + 0.16 * k.scale);
            tr.size1 = (float) (0.42 + 0.65 * k.scale);
            tr.alpha = k == NavalGunnery.Kind.LIGHT ? 0.24f : 0.45f;
            tr.r = 0.92f; tr.g = 0.91f; tr.b = 0.88f;
            tr.rot = RNG.nextFloat() * Mth.TWO_PI;
            tr.rotVel = (RNG.nextFloat() - 0.5f) * 0.03f;
            tr.row = 1; tr.col = RNG.nextInt(4);
            tr.glowTicks = 2;
            tr.maxAge = (int) (10 + 9 * k.scale);
            addPuff(tr);
        }
    }

    // ------------------------------------------------------------------ shake & delayed audio

    private static void addShake(double jolt, double shudder) {
        trauma = Math.min(2.0, trauma + jolt);
        rumble = Math.min(1.6, rumble + shudder);
        peakRecordedShake = Math.max(peakRecordedShake, trauma + rumble);
    }

    private static void playGunReport(Vec3 at, NavalGunnery.Kind k, double dist, boolean capital) {
        String report = capital && k == NavalGunnery.Kind.HEAVY ? "cannon_battleship" : k.sound;
        float jitter = (RNG.nextFloat() - 0.5f) * 0.06f;
        if (dist < 55) {
            playSpatial(NavalRegistry.sound(report), at.x, at.y, at.z, (float) (0.85 + 0.25 * k.scale), k.pitch + jitter, dist);
            if (k.scale >= 1.5) {
                DELAYED_SOUNDS.add(new DelayedSound(2, NavalRegistry.sound("cannon_distant"),
                        at.x, at.y, at.z, (float) (0.42 * (k.scale / 2.8)), 0.95f + jitter));
            }
        } else if (dist < 145) {
            float blend = (float) ((dist - 55) / 90.0);
            queueSound(NavalRegistry.sound(report), at.x, at.y, at.z, (1f - blend * 0.65f) * (float) (0.75 + 0.2 * k.scale), k.pitch * 0.95f + jitter, dist);
            if (k.scale >= 1.0) {
                queueSound(NavalRegistry.sound("cannon_distant"), at.x, at.y, at.z, (0.35f + 0.65f * blend) * (float) (0.55 + 0.22 * k.scale), 0.92f + jitter, dist);
            }
        } else if (dist < 360) {
            queueSound(NavalRegistry.sound("cannon_distant"), at.x, at.y, at.z, (float) (0.65 + 0.25 * k.scale), 0.86f + jitter, dist);
        }
    }

    private static void queueSound(SoundEvent ev, double x, double y, double z, float gain, float pitch, double dist) {
        int delay = dist < 26 ? 0 : Math.min(38, (int) ((dist - 26) / 13.0));
        if (delay <= 0) playSpatial(ev, x, y, z, gain, pitch, dist);
        else DELAYED_SOUNDS.add(new DelayedSound(delay, ev, x, y, z, gain, pitch));
    }

    private static void playSpatial(SoundEvent ev, double sx, double sy, double sz, float baseGain, float pitch, double dist) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        float master;
        try { master = NavalConfig.NAVAL_VOLUME.get().floatValue(); } catch (IllegalStateException e) { master = 1f; }
        if (master <= 0.001f) return;
        Vec3 eye = mc.player.getEyePosition();
        Vec3 delta = new Vec3(sx - eye.x, sy - eye.y, sz - eye.z);
        double d = Math.max(0.01, delta.length());
        // Place within OpenAL's 16-block linear window along the true 3D bearing so stereo panning works out to 360 blocks
        double placedDist = Math.min(d, 5.5);
        Vec3 pos = eye.add(delta.scale(placedDist / d));
        float atten = (float) (1.0 / (1.0 + dist / 58.0));
        float vol = Mth.clamp(baseGain * atten * master, 0.015f, 1.0f);
        mc.getSoundManager().play(new SimpleSoundInstance(
                ev.getLocation(), SoundSource.NEUTRAL, vol, Mth.clamp(pitch, 0.5f, 2.0f),
                SoundInstance.createUnseededRandom(), false, 0, SoundInstance.Attenuation.LINEAR,
                pos.x, pos.y, pos.z, false));
    }

    // ------------------------------------------------------------------ Forge client events

    @SubscribeEvent
    public static void clientTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) { clear(); return; }
        if (mc.isPaused()) return;

        prevTrauma = trauma;
        prevRumble = rumble;
        trauma *= 0.74;
        rumble *= 0.88;
        if (trauma < 1e-4) trauma = 0;
        if (rumble < 1e-4) rumble = 0;
        shakePhase += 1.0;

        int smoke = 0;
        for (Iterator<Puff> it = PUFFS.iterator(); it.hasNext(); ) {
            Puff p = it.next();
            p.step();
            if (p.age >= p.maxAge) it.remove();
            else if (!p.additive && p.row <= 1) smoke++;
        }
        activeSmokeCount = smoke;

        for (Iterator<Flash> it = FLASHES.iterator(); it.hasNext(); ) {
            Flash f = it.next();
            if (++f.age >= f.maxAge) it.remove();
        }
        for (Iterator<Column> it = COLUMNS.iterator(); it.hasNext(); ) {
            Column c = it.next();
            if (++c.age >= c.maxAge) it.remove();
        }
        if (!DELAYED_SOUNDS.isEmpty() && mc.player != null) {
            Vec3 eye = mc.player.getEyePosition();
            for (int i = DELAYED_SOUNDS.size() - 1; i >= 0; i--) {
                DelayedSound ds = DELAYED_SOUNDS.get(i);
                if (ds.ticksLeft <= 1) {
                    DELAYED_SOUNDS.remove(i);
                    double dist = eye.distanceTo(new Vec3(ds.x, ds.y, ds.z));
                    playSpatial(ds.event, ds.x, ds.y, ds.z, ds.gain, ds.pitch, dist);
                } else {
                    DELAYED_SOUNDS.set(i, new DelayedSound(ds.ticksLeft - 1, ds.event, ds.x, ds.y, ds.z, ds.gain, ds.pitch));
                }
            }
        }
    }

    @SubscribeEvent
    public static void cameraShake(ViewportEvent.ComputeCameraAngles e) {
        float partial = (float) e.getPartialTick();
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && mc.getCameraEntity() == mc.player && mc.options.getCameraType().isFirstPerson()
                && mc.player.getVehicle() instanceof NavalVessel v && v.spec() != null) {
            int gi = v.gunOf(mc.player);
            if (gi >= 0 && gi < v.spec().guns().size()) {
                HullSpec.Gun gun = v.spec().guns().get(gi);
                NavalGunnery.Kind kind = NavalGunnery.Kind.of(gun.kind());
                double b = Math.toRadians(v.gunBearing(gi, partial));
                double sightUp = switch (kind) {
                    case LIGHT -> 0.50;
                    case SECONDARY -> 0.68;
                    case MEDIUM -> 0.92;
                    case HEAVY -> 1.18;
                };
                VesselPose pose = v.computePose(partial);
                Vec3 optic = pose.toWorld(gun.x() + Math.sin(b) * 0.24, gun.y() + gun.axis() + sightUp, gun.z() + Math.cos(b) * 0.24);
                try { PLACE_CAMERA.invoke(e.getCamera(), optic); }
                catch (ReflectiveOperationException ex) { throw new IllegalStateException(ex); }
            }
        }
        boolean enabled;
        double intensity;
        try {
            enabled = NavalConfig.SCREEN_SHAKE.get();
            intensity = NavalConfig.SHAKE_INTENSITY.get();
        } catch (IllegalStateException ex) {
            enabled = true; intensity = 1.0;
        }
        if (!enabled || intensity <= 0) return;
        double tr = Mth.lerp(partial, prevTrauma, trauma);
        double rm = Mth.lerp(partial, prevRumble, rumble);
        if (tr <= 1e-4 && rm <= 1e-4) return;
        double t = shakePhase + partial;
        double high = tr * Math.min(1.4, tr * 0.85 + 0.35);
        double low = rm * 0.75;
        float dPitch = (float) ((Math.sin(t * 2.45) * 1.65 * high + Math.sin(t * 0.78 + 0.6) * 1.05 * low) * intensity);
        float dYaw = (float) ((Math.cos(t * 2.05 + 1.1) * 1.05 * high + Math.sin(t * 0.63 + 2.1) * 0.75 * low) * intensity);
        float dRoll = (float) ((Math.sin(t * 2.85 + 0.4) * 1.35 * high + Math.cos(t * 0.91) * 1.15 * low) * intensity);
        e.setPitch(e.getPitch() + dPitch);
        e.setYaw(e.getYaw() + dYaw);
        e.setRoll(e.getRoll() + dRoll);
    }

    // ------------------------------------------------------------------ rendering

    @SubscribeEvent
    public static void render(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;
        if (PUFFS.isEmpty() && FLASHES.isEmpty() && COLUMNS.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;

        Camera cam = e.getCamera();
        Vec3 c = cam.getPosition();
        float partial = e.getPartialTick();
        PoseStack pose = e.getPoseStack();
        pose.pushPose();
        pose.translate(-c.x, -c.y, -c.z);
        Matrix4f mat = pose.last().pose();
        Quaternionf camRot = cam.rotation();

        mc.gameRenderer.lightTexture().turnOnLightLayer();
        RenderSystem.enableBlend();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        RenderSystem.setShader(GameRenderer::getPositionColorTexLightmapShader);
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);

        // Pass 1: 3D rising/collapsing water splash columns
        if (!COLUMNS.isEmpty()) {
            RenderSystem.defaultBlendFunc();
            RenderSystem.setShaderTexture(0, COLUMN);
            BufferBuilder buf = Tesselator.getInstance().getBuilder();
            buf.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR_TEX_LIGHTMAP);
            for (Column col : COLUMNS) drawColumn(mc, buf, mat, col, partial);
            BufferUploader.drawWithShader(buf.end());
        }

        // Partition puffs into depth-sorted translucent (smoke/spray/rings) and additive (flashes/fireballs)
        List<Puff> solidPuffs = null;
        List<Puff> addPuffs = null;
        for (Puff p : PUFFS) {
            if (p.additive) {
                if (addPuffs == null) addPuffs = new ArrayList<>(64);
                addPuffs.add(p);
            } else {
                if (solidPuffs == null) solidPuffs = new ArrayList<>(PUFFS.size());
                double px = Mth.lerp(partial, p.xo, p.x) - c.x;
                double py = Mth.lerp(partial, p.yo, p.y) - c.y;
                double pz = Mth.lerp(partial, p.zo, p.z) - c.z;
                p.sortDist = px * px + py * py + pz * pz;
                solidPuffs.add(p);
            }
        }

        RenderSystem.setShaderTexture(0, ATLAS);

        // Pass 2: Back-to-front depth-sorted volumetric smoke, spray and water rings
        if (solidPuffs != null && !solidPuffs.isEmpty()) {
            solidPuffs.sort(Comparator.comparingDouble((Puff p) -> p.sortDist).reversed());
            RenderSystem.defaultBlendFunc();
            BufferBuilder buf = Tesselator.getInstance().getBuilder();
            buf.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR_TEX_LIGHTMAP);
            for (Puff p : solidPuffs) drawPuff(mc, buf, mat, camRot, p, partial);
            BufferUploader.drawWithShader(buf.end());
        }

        // Pass 3: Additive muzzle-flash spears, shock stars, fireballs and deck light wash
        if ((addPuffs != null && !addPuffs.isEmpty()) || !FLASHES.isEmpty()) {
            RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
            BufferBuilder buf = Tesselator.getInstance().getBuilder();
            buf.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR_TEX_LIGHTMAP);
            if (addPuffs != null) for (Puff p : addPuffs) drawPuff(mc, buf, mat, camRot, p, partial);
            for (Flash f : FLASHES) drawFlash(buf, mat, f, partial);
            BufferUploader.drawWithShader(buf.end());
        }

        RenderSystem.defaultBlendFunc();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        pose.popPose();
    }

    private static void drawColumn(Minecraft mc, BufferBuilder buf, Matrix4f mat, Column col, float partial) {
        float u = Mth.clamp((col.age + partial) / col.maxAge, 0f, 1f);
        float h;
        if (u < 0.23f) {
            h = col.peakHeight * (1f - (float) Math.pow(1f - u / 0.23f, 2.6));
        } else if (u < 0.44f) {
            float t = (u - 0.23f) / 0.21f;
            h = col.peakHeight * (1f - 0.08f * t * t);
        } else {
            float t = (u - 0.44f) / 0.56f;
            h = col.peakHeight * 0.92f * (1f - (float) Math.pow(t, 1.7));
        }
        if (h <= 0.08f) return;
        float w = col.radius * (0.82f + 0.72f * u);
        int alpha = Mth.clamp((int) (255 * Math.min(0.96f, 1.25f * (1f - (float) Math.pow(u, 1.75)))), 0, 255);
        if (alpha < 4) return;
        int light = LevelRenderer.getLightColor(mc.level, BlockPos.containing(col.x, col.y + 1.0, col.z));
        float y0 = (float) col.y, y1 = (float) (col.y + h);
        for (int k = 0; k < 3; k++) {
            double ang = k * Math.PI / 3.0;
            float dx = (float) (Math.cos(ang) * w), dz = (float) (Math.sin(ang) * w);
            float x0 = (float) col.x - dx, z0 = (float) col.z - dz;
            float x1 = (float) col.x + dx, z1 = (float) col.z + dz;
            buf.vertex(mat, x0, y0, z0).color(255, 255, 255, alpha).uv(0f, 1f).uv2(light).endVertex();
            buf.vertex(mat, x1, y0, z1).color(255, 255, 255, alpha).uv(1f, 1f).uv2(light).endVertex();
            buf.vertex(mat, x1, y1, z1).color(255, 255, 255, alpha).uv(1f, 0f).uv2(light).endVertex();
            buf.vertex(mat, x0, y1, z0).color(255, 255, 255, alpha).uv(0f, 0f).uv2(light).endVertex();
        }
    }

    private static void drawFlash(BufferBuilder buf, Matrix4f mat, Flash f, float partial) {
        float u = Mth.clamp((f.age + partial) / f.maxAge, 0f, 1f);
        float len = f.length * (0.65f + 0.5f * (float) Math.sin(u * Math.PI));
        float hw = f.width * (1.05f - 0.55f * u);
        int alpha = Mth.clamp((int) (255 * (1f - u * u)), 0, 255);
        if (alpha < 4) return;

        Vec3 dir = new Vec3(f.dx, f.dy, f.dz);
        Vec3 side = Math.abs(dir.y) > 0.9 ? new Vec3(1, 0, 0) : new Vec3(-dir.z, 0, dir.x).normalize();
        Vec3 up = side.cross(dir).normalize();
        float u0 = f.col * 0.25f, u1 = u0 + 0.25f, v0 = 2 * 0.25f, v1 = v0 + 0.25f;
        int full = LightTexture.FULL_BRIGHT;

        for (Vec3 axis : new Vec3[]{side, up}) {
            float ax = (float) (axis.x * hw), ay = (float) (axis.y * hw), az = (float) (axis.z * hw);
            float bx = (float) f.x, by = (float) f.y, bz = (float) f.z;
            float tx = (float) (f.x + dir.x * len), ty = (float) (f.y + dir.y * len), tz = (float) (f.z + dir.z * len);
            buf.vertex(mat, bx - ax, by - ay, bz - az).color(255, 240, 200, alpha).uv(u0, v1).uv2(full).endVertex();
            buf.vertex(mat, bx + ax, by + ay, bz + az).color(255, 240, 200, alpha).uv(u1, v1).uv2(full).endVertex();
            buf.vertex(mat, tx + ax * 0.45f, ty + ay * 0.45f, tz + az * 0.45f).color(255, 195, 110, alpha).uv(u1, v0).uv2(full).endVertex();
            buf.vertex(mat, tx - ax * 0.45f, ty - ay * 0.45f, tz - az * 0.45f).color(255, 195, 110, alpha).uv(u0, v0).uv2(full).endVertex();
        }
    }

    private static void drawPuff(Minecraft mc, BufferBuilder buf, Matrix4f mat, Quaternionf camRot, Puff p, float partial) {
        float life = Mth.clamp((p.age + partial) / p.maxAge, 0f, 1f);
        float grow = 1f - (1f - life) * (1f - life);
        float half = Mth.lerp(grow, p.size0, p.size1) * 0.5f;
        float fadeIn = p.additive ? 1f : Mth.clamp((p.age + partial) / 2.2f, 0.25f, 1f);
        float fadeOut = p.additive ? (1f - life * life) : (float) Math.pow(1f - life, 1.35);
        int alpha = Mth.clamp((int) (p.alpha * fadeIn * fadeOut * 255f), 0, 255);
        if (alpha < 3) return;

        float px = (float) Mth.lerp(partial, p.xo, p.x);
        float py = (float) Mth.lerp(partial, p.yo, p.y);
        float pz = (float) Mth.lerp(partial, p.zo, p.z);

        int light;
        float cr = p.r, cg = p.g, cb = p.b;
        if (p.additive) {
            light = LightTexture.FULL_BRIGHT;
        } else {
            int worldLight = LevelRenderer.getLightColor(mc.level, BlockPos.containing(px, py + 0.3, pz));
            if (p.glowTicks > 0 && p.age < p.glowTicks) {
                float glow = 1f - (p.age + partial) / p.glowTicks;
                int block = Math.max(worldLight & 0xFFFF, (int) (240 * glow));
                int sky = (worldLight >> 16) & 0xFFFF;
                light = (sky << 16) | block;
                cr = Mth.lerp(glow * 0.7f, cr, 1.0f);
                cg = Mth.lerp(glow * 0.7f, cg, 0.82f);
                cb = Mth.lerp(glow * 0.7f, cb, 0.55f);
            } else {
                light = worldLight;
            }
        }
        int ir = Mth.clamp((int) (cr * 255f), 0, 255);
        int ig = Mth.clamp((int) (cg * 255f), 0, 255);
        int ib = Mth.clamp((int) (cb * 255f), 0, 255);

        float u0 = p.col * 0.25f + 0.002f, u1 = (p.col + 1) * 0.25f - 0.002f;
        float v0 = p.row * 0.25f + 0.002f, v1 = (p.row + 1) * 0.25f - 0.002f;
        float ang = p.rot + p.rotVel * partial;
        float cs = Mth.cos(ang) * half, sn = Mth.sin(ang) * half;

        if (p.flat) {
            buf.vertex(mat, px - cs + sn, py, pz - sn - cs).color(ir, ig, ib, alpha).uv(u0, v1).uv2(light).endVertex();
            buf.vertex(mat, px + cs + sn, py, pz + sn - cs).color(ir, ig, ib, alpha).uv(u1, v1).uv2(light).endVertex();
            buf.vertex(mat, px + cs - sn, py, pz + sn + cs).color(ir, ig, ib, alpha).uv(u1, v0).uv2(light).endVertex();
            buf.vertex(mat, px - cs - sn, py, pz - sn + cs).color(ir, ig, ib, alpha).uv(u0, v0).uv2(light).endVertex();
            return;
        }

        Vector3f c0 = new Vector3f(-cs + sn, -sn - cs, 0).rotate(camRot);
        Vector3f c1 = new Vector3f(cs + sn, sn - cs, 0).rotate(camRot);
        Vector3f c2 = new Vector3f(cs - sn, sn + cs, 0).rotate(camRot);
        Vector3f c3 = new Vector3f(-cs - sn, -sn + cs, 0).rotate(camRot);

        buf.vertex(mat, px + c0.x, py + c0.y, pz + c0.z).color(ir, ig, ib, alpha).uv(u0, v1).uv2(light).endVertex();
        buf.vertex(mat, px + c1.x, py + c1.y, pz + c1.z).color(ir, ig, ib, alpha).uv(u1, v1).uv2(light).endVertex();
        buf.vertex(mat, px + c2.x, py + c2.y, pz + c2.z).color(ir, ig, ib, alpha).uv(u1, v0).uv2(light).endVertex();
        buf.vertex(mat, px + c3.x, py + c3.y, pz + c3.z).color(ir, ig, ib, alpha).uv(u0, v0).uv2(light).endVertex();
    }
}
