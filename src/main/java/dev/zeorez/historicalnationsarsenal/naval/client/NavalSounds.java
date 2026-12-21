package dev.zeorez.historicalnationsarsenal.naval.client;

import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalConfig;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.naval.VesselPose;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;

/**
 * Complete maritime audio environment per vessel (voice-limited to nearest 6 vessels):
 * - Engine startup chuff/spool one-shot and continuous speed- & telegraph-dependent engine loops (deep turbine/diesel for large ships).
 * - Hull-water bow wash & wave slap, crossfading smoothly into muffled underwater pressure ambience for submerged submarines.
 * - Enclosed interior room acoustics (muffled exterior water, deeper mechanical engine resonance).
 * - Docking contact creaks and periodic hull stress creaks when heeling, damaged or diving deep.
 */
final class NavalSounds {
    private NavalSounds() {}
    private static final int VOICES = 6;

    static final class VoiceState {
        final Loop[] loops;
        int prevOrder;
        boolean prevDocked;
        int nextCreakAt;

        VoiceState(Loop[] loops, int order, boolean docked, int nextCreakAt) {
            this.loops = loops;
            this.prevOrder = order;
            this.prevDocked = docked;
            this.nextCreakAt = nextCreakAt;
        }
    }

    private static final Map<NavalVessel, VoiceState> STATES = new HashMap<>();

    static boolean listenerInsideRoom(NavalVessel v, LocalPlayer p) {
        HullSpec s = v.spec();
        if (s == null || s.rooms().isEmpty()) return false;
        Vec3 eye = p.getEyePosition();
        if (!v.getBoundingBox().inflate(1.5, 2.5, 1.5).contains(eye)) return false;
        Vec3 l = v.pose().toFrame(eye.x, eye.y, eye.z);
        for (HullSpec.Box r : s.rooms()) if (r.contains(l.x, l.y, l.z)) return true;
        return false;
    }

    static void tick(NavalVessel v) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        HullSpec s = v.spec();
        if (p == null || s == null) return;
        double d = p.distanceToSqr(v);
        boolean wanted = d < 140 * 140 && (STATES.containsKey(v) || STATES.size() < VOICES);
        VoiceState st = STATES.get(v);
        if (wanted && st == null) {
            boolean large = s.length() > 35;
            Loop[] loops = s.submarine()
                    ? new Loop[]{
                    new Loop(v, NavalRegistry.sound(large ? "engine_large" : "engine_small"), Loop.ENGINE),
                    new Loop(v, NavalRegistry.sound("hull_water"), Loop.WATER),
                    new Loop(v, NavalRegistry.sound("underwater"), Loop.UNDERWATER)}
                    : new Loop[]{
                    new Loop(v, NavalRegistry.sound(large ? "engine_large" : "engine_small"), Loop.ENGINE),
                    new Loop(v, NavalRegistry.sound("hull_water"), Loop.WATER)};
            st = new VoiceState(loops, v.order(), v.flag(NavalVessel.DOCKED), v.tickCount + 120);
            STATES.put(v, st);
            for (Loop l : loops) mc.getSoundManager().play(l);
        } else if (!wanted && st != null) {
            stop(v);
            return;
        }
        if (st == null) return;

        float master = NavalConfig.NAVAL_VOLUME.get().floatValue();
        // 1. Engine startup one-shot when telegraph moves out of STOP
        int curOrder = v.order();
        if (st.prevOrder == 0 && curOrder != 0 && v.fuel() > 0 && master > 0.01f) {
            Vec3 eng = v.pose().toWorld(0, .7, -s.length() * .2);
            float pitch = (float) Mth.clamp(Math.pow(24.0 / Math.max(8.0, s.length()), 0.22), 0.65, 1.25);
            playOneShot(mc, NavalRegistry.sound("engine_start"), eng, 0.85f * master, pitch);
        }
        st.prevOrder = curOrder;

        // 2. Docking fender/mooring contact sound
        boolean docked = v.flag(NavalVessel.DOCKED);
        if (!st.prevDocked && docked && v.tickCount > 30 && master > 0.01f) {
            playOneShot(mc, NavalRegistry.sound("creak"), v.position(), 0.7f * master, 0.75f);
        }
        st.prevDocked = docked;

        // 3. Periodic hull creaks under roll/heel, battle damage or submarine pressure
        if (v.tickCount >= st.nextCreakAt && d < 48 * 48 && master > 0.01f) {
            boolean stressed = Math.abs(Math.toDegrees(v.heel())) > 1.3
                    || v.health() < s.health() * 0.65
                    || (s.submarine() && v.depth() > 2.5f);
            if (stressed) {
                float pitch = s.submarine() && v.depth() > 2.5f ? 0.78f : (float) (0.85 + p.getRandom().nextFloat() * 0.3);
                playOneShot(mc, NavalRegistry.sound("creak"), v.position(), 0.55f * master, pitch);
            }
            st.nextCreakAt = v.tickCount + 130 + p.getRandom().nextInt(150);
        }
    }

    private static void playOneShot(Minecraft mc, SoundEvent ev, Vec3 at, float vol, float pitch) {
        mc.getSoundManager().play(new SimpleSoundInstance(
                ev.getLocation(), SoundSource.NEUTRAL, Mth.clamp(vol, 0.02f, 1.5f), pitch,
                SoundInstance.createUnseededRandom(), false, 0, SoundInstance.Attenuation.LINEAR,
                at.x, at.y, at.z, false));
    }

    static void stop(NavalVessel v) {
        VoiceState st = STATES.remove(v);
        if (st != null) for (Loop l : st.loops) l.done();
    }

    static final class Loop extends AbstractTickableSoundInstance {
        static final int ENGINE = 0, WATER = 1, UNDERWATER = 2;
        private final NavalVessel v;
        private final int kind;
        private float level;

        Loop(NavalVessel v, SoundEvent ev, int kind) {
            super(ev, SoundSource.NEUTRAL, SoundInstance.createUnseededRandom());
            this.v = v;
            this.kind = kind;
            looping = true;
            delay = 0;
            volume = 0.01f;
            attenuation = Attenuation.LINEAR;
            x = v.getX(); y = v.getY(); z = v.getZ();
        }

        void done() { stop(); }

        @Override
        public void tick() {
            Minecraft mc = Minecraft.getInstance();
            HullSpec s = v.spec();
            if (v.isRemoved() || s == null || mc.player == null) { stop(); return; }
            double size = s.length();
            double frac = Math.abs(v.speed()) / Math.max(1e-4, v.maxSpeed());
            float master = NavalConfig.NAVAL_VOLUME.get().floatValue();
            boolean inside = listenerInsideRoom(v, mc.player);
            double subFactor = s.submarine() ? Mth.clamp(v.depth() / 2.2, 0.0, 1.0) : 0.0;
            boolean listenerSubmerged = mc.player.isEyeInFluid(FluidTags.WATER) || (inside && subFactor > 0.35);

            float target;
            if (kind == ENGINE) {
                double order = Math.abs(v.order()) / 4.0;
                double base = v.fuel() > 0 ? (v.order() == 0 && frac < 0.02 ? 0.08 : 0.24 + 0.54 * order + 0.22 * frac) : 0.0;
                target = (float) (base * Mth.clamp(size / 30.0, 0.5, 1.55) * (inside ? 1.18 : 1.0) * (1.0 - 0.32 * subFactor));
                double electricPitch = s.submarine() && subFactor > 0.5 ? 0.88 : 1.0;
                pitch = (float) Mth.clamp((0.74 + 0.44 * frac + 0.14 * order) * Math.pow(30.0 / Math.max(6.0, size), 0.18)
                        * (inside ? 0.93 : 1.0) * electricPitch, 0.5, 1.6);
                Vec3 stern = v.pose().toWorld(0, .6, -size * .28);
                x = stern.x; y = stern.y; z = stern.z;
            } else if (kind == WATER) {
                double idleLap = 0.06;
                target = (float) ((idleLap + frac * 0.94) * Mth.clamp(size / 25.0, 0.4, 1.75)
                        * (inside ? 0.42 : 1.0) * (1.0 - 0.82 * subFactor));
                pitch = (float) (0.80 + 0.30 * frac);
                Vec3 bow = v.pose().toWorld(0, .3, size * .24);
                x = bow.x; y = bow.y; z = bow.z;
            } else {
                // UNDERWATER pressure & hydrophone ambience
                double active = Math.max(subFactor, listenerSubmerged ? 0.5 : 0.0) * (inside ? 1.0 : 0.65);
                target = (float) (active * (0.45 + 0.45 * frac));
                pitch = (float) (0.85 + 0.22 * frac);
                Vec3 mid = v.pose().toWorld(0, .4, 0);
                x = mid.x; y = mid.y; z = mid.z;
            }
            level += (target - level) * 0.08f;
            volume = Math.max(0.001f, level * master * 2.1f);
        }
    }
}
