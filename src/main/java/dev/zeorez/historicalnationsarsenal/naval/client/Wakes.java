package dev.zeorez.historicalnationsarsenal.naval.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalConfig;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.naval.VesselPose;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

/**
 * Client-only water effects drawn as translucent foam meshes on the water surface: a widening turbulent trail, the two
 * diverging Kelvin arms, a bow wave, hull foam along the waterline and propeller churn. Nothing touches water blocks.
 * Trails outlive their vessel briefly so a ship that leaves view or stops still leaves a fading wake.
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, value = Dist.CLIENT)
public final class Wakes {
    private Wakes() {}
    private static final ResourceLocation FOAM = ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "textures/naval/foam.png");
    private static final ResourceLocation CHURN = ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "textures/naval/foam_churn.png");
    private static final ResourceLocation CREST = ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "textures/naval/foam_crest.png");

    /** One sample of the stern's path. spread grows with age; strength is set from speed and hull size when laid. */
    static final class Point {
        final double x, y, z, dirX, dirZ, half, strength, spreadRate;
        int age;
        Point(double x, double y, double z, double dirX, double dirZ, double half, double strength, double spreadRate) {
            this.x = x; this.y = y; this.z = z; this.dirX = dirX; this.dirZ = dirZ; this.half = half; this.strength = strength; this.spreadRate = spreadRate;
        }
    }
    static final class Trail {
        final ArrayDeque<Point> points = new ArrayDeque<>();
        NavalVessel vessel;
        int idle;
    }
    private static final Map<Integer, Trail> TRAILS = new HashMap<>();

    static int lifetime() {
        return switch (NavalConfig.quality()) { case LOW -> 70; case MEDIUM -> 140; case HIGH -> 220; case ULTRA -> 320; };
    }

    static void forget(NavalVessel v) {
        Trail t = TRAILS.get(v.getId());
        if (t != null) t.vessel = null;
    }

    static void tick(NavalVessel v) {
        HullSpec s = v.spec();
        Minecraft mc = Minecraft.getInstance();
        if (s == null || mc.player == null) return;
        double range = NavalConfig.EFFECT_DISTANCE.get();
        if (mc.player.distanceToSqr(v) > range * range) return;
        Trail t = TRAILS.computeIfAbsent(v.getId(), k -> new Trail());
        t.vessel = v;
        double max = Math.max(1e-4, v.maxSpeed());
        double frac = Math.abs(v.speed()) / max;
        boolean surfaced = !s.submarine() || v.depth() < s.height() * .5;
        VesselPose p = v.pose();
        int every = NavalConfig.quality() == NavalConfig.Quality.LOW ? 4 : 2;
        if (surfaced && frac > .03 && v.tickCount % every == 0) {
            Vec3 stern = p.toWorld(0, 0, -s.length() / 2 + .3);
            Vec3 f = p.forward();
            double strength = Mth.clamp(frac, 0, 1) * Mth.clamp(.45 + s.length() / 60, .5, 2) * s.wake();
            t.points.addFirst(new Point(stern.x, v.getY(), stern.z, f.x, f.z, s.beam() * .32, strength, Math.abs(v.speed()) * .36));
        }
        int life = lifetime();
        for (Iterator<Point> it = t.points.iterator(); it.hasNext(); ) if (++it.next().age > life) it.remove();
        // spray from the bow and churn at the stern, scaled by speed and size; vanilla particles only add sparkle
        if (surfaced && mc.level != null) {
            int amount = (int) (frac * frac * Math.min(6, s.length() / 10) * (NavalConfig.quality().ordinal() + 1) * .6);
            for (int i = 0; i < amount; i++) {
                double side = mc.level.random.nextBoolean() ? 1 : -1;
                Vec3 b = p.toWorld(side * s.beam() * (.12 + mc.level.random.nextDouble() * .2), .15, s.length() / 2 - .6 - mc.level.random.nextDouble() * 1.5);
                Vec3 out = p.toWorld(side, 0, 0).subtract(p.x, p.y, p.z).scale(.08 + frac * .12);
                mc.level.addParticle(ParticleTypes.SPLASH, b.x, b.y, b.z, out.x, .12 + frac * .15, out.z);
            }
            if (Math.abs(v.order()) > 0 && v.tickCount % 3 == 0) {
                Vec3 st = p.toWorld((mc.level.random.nextDouble() - .5) * s.beam() * .5, .05, -s.length() / 2 - .4);
                mc.level.addParticle(ParticleTypes.BUBBLE_POP, st.x, st.y, st.z, 0, .02, 0);
            }
        } else if (!surfaced && mc.level != null) {
            // Submerged submarine propeller cavitation bubbles & ballast vent stream
            if ((Math.abs(v.order()) > 0 || Math.abs(v.depth() - v.depthOrder()) > .15f) && v.tickCount % 2 == 0) {
                Vec3 st = p.toWorld((mc.level.random.nextDouble() - .5) * s.beam() * .35, -.35, -s.length() / 2 - .3);
                mc.level.addParticle(ParticleTypes.BUBBLE, st.x, st.y, st.z, 0, .03, 0);
                if (Math.abs(v.depth() - v.depthOrder()) > .25f) {
                    Vec3 vent = p.toWorld((mc.level.random.nextBoolean() ? 1 : -1) * (s.beam() * .5 + .15), .35, (mc.level.random.nextDouble() - .5) * s.length() * .4);
                    mc.level.addParticle(ParticleTypes.BUBBLE_COLUMN_UP, vent.x, vent.y, vent.z, 0, .06, 0);
                }
            }
        }
    }

    @SubscribeEvent public static void render(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS || TRAILS.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        Camera cam = e.getCamera();
        Vec3 c = cam.getPosition();
        PoseStack pose = e.getPoseStack();
        pose.pushPose();
        pose.translate(-c.x, -c.y, -c.z);
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        float partial = e.getPartialTick();
        double time = (mc.level.getGameTime() + partial) / 20.0;
        VertexConsumer foam = buffers.getBuffer(RenderType.entityTranslucent(FOAM));
        Matrix4f m = pose.last().pose();
        Matrix3f n = pose.last().normal();
        for (Iterator<Map.Entry<Integer, Trail>> it = TRAILS.entrySet().iterator(); it.hasNext(); ) {
            Trail t = it.next().getValue();
            if (t.vessel == null || t.vessel.isRemoved()) {
                if (t.points.isEmpty() || ++t.idle > 600) { it.remove(); continue; }
                // keep ageing trails of vessels that left render range
                if (mc.level.getGameTime() % 2 == 0) for (Iterator<Point> pi = t.points.iterator(); pi.hasNext(); ) if (++pi.next().age > lifetime()) pi.remove();
            }
            trail(mc, t, m, n, foam, time);
        }
        buffers.endBatch(RenderType.entityTranslucent(FOAM));
        VertexConsumer churn = buffers.getBuffer(RenderType.entityTranslucent(CHURN));
        for (Trail t : TRAILS.values()) {
            core(mc, t, m, n, churn, time);
            if (t.vessel != null && !t.vessel.isRemoved()) propWash(mc, t.vessel, partial, m, n, churn, time);
        }
        buffers.endBatch(RenderType.entityTranslucent(CHURN));
        VertexConsumer crest = buffers.getBuffer(RenderType.entityTranslucent(CREST));
        for (Trail t : TRAILS.values()) {
            arms(mc, t, m, n, crest, time);
            if (t.vessel != null && !t.vessel.isRemoved()) hull(mc, t.vessel, partial, m, n, crest, time);
        }
        buffers.endBatch(RenderType.entityTranslucent(CREST));
        pose.popPose();
    }

    private static int light(Minecraft mc, double x, double y, double z) {
        return LevelRenderer.getLightColor(mc.level, BlockPos.containing(x, y + .5, z));
    }

    private static void quad(VertexConsumer out, Matrix4f m, Matrix3f n, int light, float a,
                             double x0, double y0, double z0, float u0, float v0, double x1, double y1, double z1, float u1, float v1,
                             double x2, double y2, double z2, float u2, float v2, double x3, double y3, double z3, float u3, float v3) {
        int al = Mth.clamp((int) (a * 255), 0, 255);
        if (al < 3) return;
        out.vertex(m, (float) x0, (float) y0, (float) z0).color(255, 255, 255, al).uv(u0, v0).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(n, 0, 1, 0).endVertex();
        out.vertex(m, (float) x1, (float) y1, (float) z1).color(255, 255, 255, al).uv(u1, v1).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(n, 0, 1, 0).endVertex();
        out.vertex(m, (float) x2, (float) y2, (float) z2).color(255, 255, 255, al).uv(u2, v2).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(n, 0, 1, 0).endVertex();
        out.vertex(m, (float) x3, (float) y3, (float) z3).color(255, 255, 255, al).uv(u3, v3).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(n, 0, 1, 0).endVertex();
    }

    private static final double[] LANES = {-1, -.62, .62, 1};

    /** One length of a wake strip, solid in the middle and feathered to nothing along both edges. */
    private static void band(VertexConsumer out, Matrix4f m, Matrix3f n, int light, float a0, float a1,
                             Point p0, double y0, double sx0, double sz0, double w0, float v0,
                             Point p1, double y1, double sx1, double sz1, double w1, float v1, double tile) {
        if (a0 < .012f && a1 < .012f) return;
        for (int k = 0; k < 3; k++) {
            double l = LANES[k], r = LANES[k + 1];
            float el = k == 0 ? 0 : 1, er = k == 2 ? 0 : 1;
            corner(out, m, n, light, a0 * el, p0.x + sx0 * w0 * l, y0, p0.z + sz0 * w0 * l, (float) (.5 + w0 * l * tile), v0);
            corner(out, m, n, light, a0 * er, p0.x + sx0 * w0 * r, y0, p0.z + sz0 * w0 * r, (float) (.5 + w0 * r * tile), v0);
            corner(out, m, n, light, a1 * er, p1.x + sx1 * w1 * r, y1, p1.z + sz1 * w1 * r, (float) (.5 + w1 * r * tile), v1);
            corner(out, m, n, light, a1 * el, p1.x + sx1 * w1 * l, y1, p1.z + sz1 * w1 * l, (float) (.5 + w1 * l * tile), v1);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f m, Matrix3f n, int light, float a, double x, double y, double z, float u, float v) {
        out.vertex(m, (float) x, (float) y, (float) z).color(255, 255, 255, Mth.clamp((int) (a * 255), 0, 255)).uv(u, v)
                .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(n, 0, 1, 0).endVertex();
    }

    /** The central turbulent strip: widens and fades with age, texture drifts so it never looks painted on. */
    private static void trail(Minecraft mc, Trail t, Matrix4f m, Matrix3f n, VertexConsumer out, double time) {
        Point prev = null;
        int life = lifetime();
        float v = 0;
        for (Point p : t.points) {
            if (prev != null) {
                double w0 = prev.half + prev.age * prev.spreadRate * .35, w1 = p.half + p.age * p.spreadRate * .35;
                float a0 = (float) (prev.strength * 1.7 * Math.pow(1 - prev.age / (double) life, 1.4)), a1 = (float) (p.strength * 1.7 * Math.pow(1 - p.age / (double) life, 1.4));
                double sx0 = prev.dirZ, sz0 = -prev.dirX, sx1 = p.dirZ, sz1 = -p.dirX;
                double y0 = prev.y + .03, y1 = p.y + .03;
                float v1 = v + (float) (Math.hypot(p.x - prev.x, p.z - prev.z) / 3.5);
                float drift = (float) (time * .04);
                // world-scaled UVs (one texture tile per ~3.5 blocks) keep the lace crisp on every hull size
                band(out, m, n, light(mc, p.x, p.y, p.z), Math.min(.95f, a0), Math.min(.95f, a1), prev, y0, sx0, sz0, w0, v + drift, p, y1, sx1, sz1, w1, v1 + drift, 1 / 3.5);
                v = v1;
            }
            prev = p;
        }
    }

    /** Bright boil down the middle of the young wake: the propeller wash, narrowing and breaking up as it ages. */
    private static void core(Minecraft mc, Trail t, Matrix4f m, Matrix3f n, VertexConsumer out, double time) {
        Point prev = null;
        double life = lifetime() * .4;
        float v = 0;
        for (Point p : t.points) {
            if (p.age > life) break;
            if (prev != null) {
                double w0 = prev.half * .55 + prev.age * prev.spreadRate * .12, w1 = p.half * .55 + p.age * p.spreadRate * .12;
                float a0 = (float) (prev.strength * 1.9 * Math.pow(1 - prev.age / life, 1.8)), a1 = (float) (p.strength * 1.9 * Math.pow(1 - p.age / life, 1.8));
                double sx0 = prev.dirZ, sz0 = -prev.dirX, sx1 = p.dirZ, sz1 = -p.dirX;
                float v1 = v + (float) (Math.hypot(p.x - prev.x, p.z - prev.z) / 2.5);
                float boil = (float) (time * .11);
                band(out, m, n, light(mc, p.x, p.y, p.z), Math.min(.97f, a0), Math.min(.97f, a1), prev, prev.y + .036, sx0, sz0, w0, v - boil, p, p.y + .036, sx1, sz1, w1, v1 - boil, 1 / 2.4);
                v = v1;
            }
            prev = p;
        }
    }

    /** Kelvin arms: two crests that move outward from the track at the ship's spread rate and thin out. */
    private static void arms(Minecraft mc, Trail t, Matrix4f m, Matrix3f n, VertexConsumer out, double time) {
        Point prev = null;
        int life = lifetime();
        for (Point p : t.points) {
            if (prev != null) for (int side = -1; side <= 1; side += 2) {
                double o0 = prev.half * 1.4 + prev.age * prev.spreadRate, o1 = p.half * 1.4 + p.age * p.spreadRate;
                double w0 = .5 + prev.strength * 1.1 + prev.age * .006, w1 = .5 + p.strength * 1.1 + p.age * .006;
                double sx0 = prev.dirZ * side, sz0 = -prev.dirX * side, sx1 = p.dirZ * side, sz1 = -p.dirX * side;
                float a0 = (float) (prev.strength * 1.3 * Math.pow(1 - prev.age / (double) life, 1.1)), a1 = (float) (p.strength * 1.3 * Math.pow(1 - p.age / (double) life, 1.1));
                double y = p.y + .045;
                float scroll = (float) (time * .3);
                quad(out, m, n, light(mc, p.x, p.y, p.z), Math.min(.92f, (a0 + a1) * .5f),
                        prev.x + sx0 * o0, y, prev.z + sz0 * o0, 0, scroll,
                        prev.x + sx0 * (o0 + w0), y, prev.z + sz0 * (o0 + w0), 1, scroll,
                        p.x + sx1 * (o1 + w1), y, p.z + sz1 * (o1 + w1), 1, scroll + .25f,
                        p.x + sx1 * o1, y, p.z + sz1 * o1, 0, scroll + .25f);
            }
            prev = p;
        }
    }

    /** Bow wave, waterline foam along both sides and the propeller churn, attached to the moving hull. */
    private static void hull(Minecraft mc, NavalVessel v, float partial, Matrix4f m, Matrix3f n, VertexConsumer out, double time) {
        HullSpec s = v.spec();
        if (s.submarine() && v.depth() > s.height() * .5) return;
        VesselPose p = v.computePose(partial);
        double frac = Mth.clamp(Math.abs(v.speed()) / Math.max(1e-4, v.maxSpeed()), 0, 1);
        double half = s.length() / 2, hb = s.beam() / 2;
        double wy = v.getY() + .04 - (v.getY() - Mth.lerp(partial, v.yo, v.getY()));
        int light = light(mc, p.x, p.y, p.z);
        float scroll = (float) (time * (.4 + frac * 1.6));
        // hull foam strips from just behind the bow to the stern; always a faint ring when idle (lapping water)
        double bowLen = Math.min(s.beam() * 1.6, s.length() * .3);
        double idle = .2 + .08 * Math.sin(time * 2.1);
        float a = (float) Math.min(.95, idle + frac * .8);
        double w = .3 + frac * (.8 + s.length() * .015);
        int steps = Math.max(4, (int) (s.length() / 2));
        for (int side = -1; side <= 1; side += 2) {
            for (int i = 0; i < steps; i++) {
                double z0 = -half + s.length() * i / steps, z1 = -half + s.length() * (i + 1) / steps;
                double h0 = halfWidth(z0, half, hb, bowLen), h1 = halfWidth(z1, half, hb, bowLen);
                Vec3 in0 = p.toWorld(side * h0, 0, z0), in1 = p.toWorld(side * h1, 0, z1);
                Vec3 ou0 = p.toWorld(side * (h0 + w), 0, z0), ou1 = p.toWorld(side * (h1 + w), 0, z1);
                float fade = (float) (a * (.55 + .45 * (z0 + half) / s.length()));
                quad(out, m, n, light, fade, in0.x, wy, in0.z, 0, scroll + i * .2f, ou0.x, wy, ou0.z, 1, scroll + i * .2f,
                        ou1.x, wy, ou1.z, 1, scroll + (i + 1) * .2f, in1.x, wy, in1.z, 0, scroll + (i + 1) * .2f);
            }
            // bow wave: a raised crest peeling away from the stem, longer and higher with speed and hull size,
            // with a lower second crest outside it
            if (frac > .04) {
                double len = (2.2 + s.length() * .16) * frac, rise = Math.min(.6, .12 + frac * (.15 + s.length() * .008));
                for (int k = 0; k < 2; k++) {
                    double off = k * (.5 + len * .25), fade = k == 0 ? 1 : .55;
                    Vec3 stem = p.toWorld(side * off * .2, 0, half - .15 - off * .6), mid = p.toWorld(side * (hb * .9 + off), 0, half - bowLen * .7 - off);
                    Vec3 tip = p.toWorld(side * (hb + len * .6 + off * 1.4), 0, half - bowLen * .7 - len - off);
                    Vec3 inner = p.toWorld(side * (hb * .97 + off * .6), 0, half - bowLen - len * .6 - off);
                    double r = rise * (k == 0 ? 1 : .5);
                    quad(out, m, n, light, (float) (Math.min(.97, .45 + frac) * fade),
                            stem.x, wy + r, stem.z, 0, scroll, mid.x, wy + r * .8, mid.z, 1, scroll,
                            tip.x, wy, tip.z, 1, scroll + .6f, inner.x, wy + r * .3, inner.z, 0, scroll + .6f);
                }
            }
        }
    }

    /** Propeller wash: a boil of churned foam at the stern that follows engine orders, also while gathering way. */
    private static void propWash(Minecraft mc, NavalVessel v, float partial, Matrix4f m, Matrix3f n, VertexConsumer out, double time) {
        HullSpec s = v.spec();
        if (s.submarine() && v.depth() > s.height() * .5) return;
        double churn = Math.abs(v.order()) / 4.0;
        if (churn <= 0) return;
        VesselPose p = v.computePose(partial);
        double half = s.length() / 2, hb = s.beam() / 2;
        double wy = v.getY() + .05 - (v.getY() - Mth.lerp(partial, v.yo, v.getY()));
        int light = light(mc, p.x, p.y, p.z);
        // one patch of boiling foam: round, stretched astern, fading to nothing at the rim (overlapping sheets would cut each other out)
        int sides = 18;
        double r = hb * (.85 + churn * .8), cz = -half - r * .6, drift = time * .55;
        float a = (float) (.55 + churn * .42);
        for (int i = 0; i < sides; i++) {
            double t0 = Math.PI * 2 * i / sides, t1 = Math.PI * 2 * (i + 1) / sides;
            for (int ring = 0; ring < 2; ring++) {
                double in = ring * .5, ou = ring == 0 ? .5 : 1;
                float ao = ring == 0 ? a : 0;
                wash(out, m, n, light, p, wy, cz, r, in, t0, a, drift); wash(out, m, n, light, p, wy, cz, r, ou, t0, ao, drift);
                wash(out, m, n, light, p, wy, cz, r, ou, t1, ao, drift); wash(out, m, n, light, p, wy, cz, r, in, t1, a, drift);
            }
        }
    }

    private static void wash(VertexConsumer out, Matrix4f m, Matrix3f n, int light, VesselPose p, double y, double cz, double r, double k, double t, float a, double drift) {
        double lx = Math.cos(t) * r * k * .85, lz = Math.sin(t) * r * k * 1.25;
        Vec3 w = p.toWorld(lx, 0, cz + lz);
        corner(out, m, n, light, a, w.x, y, w.z, (float) (lx / 2.4 + drift * .3), (float) (lz / 2.4 + drift));
    }

    static double halfWidth(double z, double half, double hb, double bowLen) {
        if (z > half - bowLen) return hb * Math.max(.05, (half - z) / bowLen);
        if (z < -half + 1) return hb * .8;
        return hb;
    }
}
