package dev.zeorez.historicalnationsarsenal.naval.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalGunnery;
import dev.zeorez.historicalnationsarsenal.naval.NavalPackets;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.naval.NavalShell;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.naval.VesselPose;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import org.lwjgl.glfw.GLFW;

/** Client side of the naval engine: rendering registration, helm input, station picking, deck carrying and sound. */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class NavalClient {
    private NavalClient() {}

    public static final KeyMapping ANCHOR = new KeyMapping("key.historical_nations_arsenal.naval_anchor", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_X, "key.categories.historical_nations_arsenal");
    public static final KeyMapping HORN = new KeyMapping("key.historical_nations_arsenal.naval_horn", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_H, "key.categories.historical_nations_arsenal");
    public static final KeyMapping DIVE = new KeyMapping("key.historical_nations_arsenal.naval_dive", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_PAGE_DOWN, "key.categories.historical_nations_arsenal");
    public static final KeyMapping SURFACE = new KeyMapping("key.historical_nations_arsenal.naval_surface", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_PAGE_UP, "key.categories.historical_nations_arsenal");

    @SubscribeEvent public static void keys(RegisterKeyMappingsEvent e) {
        e.register(ANCHOR); e.register(HORN); e.register(DIVE); e.register(SURFACE);
    }

    @SubscribeEvent public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
        e.registerBlockEntityRenderer(NavalRegistry.HOIST.get(),ctx->new CraneRenderer());
        e.registerEntityRenderer(NavalRegistry.VESSEL.get(), VesselRenderer::new);
        e.registerEntityRenderer(NavalRegistry.SHELL.get(), NavalShellRenderer::new);
    }

    @SubscribeEvent public static void reload(RegisterClientReloadListenersEvent e) {
        e.registerReloadListener((ResourceManagerReloadListener) rm -> {
            VesselRenderer.clear();
            NavalShellRenderer.clear();
            NavalEffects.clear();
        });
    }

    @SubscribeEvent public static void overlays(RegisterGuiOverlaysEvent e) {
        e.registerAboveAll("naval_hud", NavalHud::render);
    }

    @SubscribeEvent public static void setup(FMLClientSetupEvent e) {
        NavalVessel.client = new NavalVessel.ClientHooks() {
            @Override public void tick(NavalVessel v, VesselPose before, VesselPose after) { NavalClient.tick(v, before, after); }
            @Override public void removed(NavalVessel v) { NavalSounds.stop(v); Wakes.forget(v); }
        };
        NavalShell.clientTick = NavalEffects::onShellTick;
        MinecraftForge.EVENT_BUS.register(Forge.class);
    }

    /** Local-player carrying: the client owns its player's movement, so the deck motion is applied here. */
    static void tick(NavalVessel v, VesselPose before, VesselPose after) {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p != null && p.level() == v.level()) {
            if (p.getVehicle() == v) {
                p.setYRot(p.getYRot() + (float) Math.toDegrees(after.yaw - before.yaw));
            } else if (!p.isPassenger() && !p.isSpectator() && !(p.getAbilities().flying && !p.onGround()) && DeckPhysics.aboard(v, before, p, 2.5)) {
                DeckPhysics.carry(p, before, after);
            }
        }
        NavalSounds.tick(v);
        Wakes.tick(v);
    }

    /** The station a player is looking at within reach, closer than any block, or -1. */
    static int pick(NavalVessel[] out) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null) return -1;
        Vec3 eye = p.getEyePosition(1), look = p.getViewVector(1);
        double reach = 4.5;
        double blockDist = mc.hitResult != null && mc.hitResult.getType() == HitResult.Type.BLOCK ? mc.hitResult.getLocation().distanceTo(eye) : 99;
        double best = Math.min(reach, blockDist + .4);
        int found = -1;
        for (NavalVessel v : DeckPhysics.vessels(mc.level)) {
            HullSpec s = v.spec();
            if (s == null || v.position().distanceToSqr(eye) > Math.pow(s.halfDiagonal() + 8, 2)) continue;
            VesselPose pose = v.pose();
            for (int i = 0; i < s.stations().size(); i++) {
                HullSpec.Station st = s.stations().get(i);
                if (st.kind().equals("engineer") || st.kind().equals("cargohand")) continue;   // crew posts, filled from the crew console
                if ((st.kind().equals("helm") || st.kind().equals("gun")) && p.getVehicle() == v) continue;
                Vec3 w = pose.toWorld(st.x(), st.y(), st.z());
                Vec3 d = w.subtract(eye);
                double t = d.dot(look);
                if (t <= 0 || t > best) continue;
                double perp = d.subtract(look.scale(t)).length();
                if (perp < .6) { best = t; found = i; out[0] = v; }
            }
        }
        return found;
    }

    public static final class Forge {
        private static byte lastRudder;
        private static boolean upWas, downWas;
        private static int resend, aimResend, fireCooldown, diveHold;
        private static float lastAimB = Float.NaN, lastAimE = Float.NaN;

        @SubscribeEvent public static void interact(InputEvent.InteractionKeyMappingTriggered e) {
            Minecraft mc = Minecraft.getInstance();
            LocalPlayer p = mc.player;
            if (e.isAttack() && p != null && p.getVehicle() instanceof NavalVessel gv && gv.gunOf(p) >= 0) {
                if (fireCooldown <= 0 && gv.gunReloadLeft(gv.gunOf(p)) == 0) {
                    HnaNetwork.sendToServer(new NavalPackets.Fire(gv.getId()));
                    fireCooldown = 2;
                }
                e.setSwingHand(false);
                e.setCanceled(true);
                return;
            }
            if (!e.isUseItem()) return;
            NavalVessel[] v = new NavalVessel[1];
            int i = pick(v);
            if (i < 0) return;
            HnaNetwork.sendToServer(new NavalPackets.Station(v[0].getId(), i));
            e.setSwingHand(true);
            e.setCanceled(true);
        }

        @SubscribeEvent public static void clientTick(TickEvent.ClientTickEvent e) {
            if (e.phase != TickEvent.Phase.END) return;
            if (fireCooldown > 0) fireCooldown--;
            Minecraft mc = Minecraft.getInstance();
            LocalPlayer p = mc.player;
            if (p == null || !(p.getVehicle() instanceof NavalVessel v) || mc.screen != null) {
                upWas = downWas = false;
                lastAimB = lastAimE = Float.NaN;
                return;
            }
            int gunIdx = v.gunOf(p);
            if (gunIdx >= 0 && v.spec() != null) {
                Vec3 look = p.getViewVector(1f);
                Vec3 loc = NavalGunnery.toLocalDir(v.pose(), look);
                float bearing = (float) Math.toDegrees(Math.atan2(loc.x, loc.z));
                float elev = (float) Math.toDegrees(Math.atan2(loc.y, Math.max(1e-4, Math.hypot(loc.x, loc.z))));
                if (Float.isNaN(lastAimB) || Math.abs(net.minecraft.util.Mth.wrapDegrees(bearing - lastAimB)) > 0.15f
                        || Math.abs(elev - lastAimE) > 0.15f || ++aimResend % 5 == 0) {
                    HnaNetwork.sendToServer(new NavalPackets.Aim(v.getId(), bearing, elev));
                    lastAimB = bearing;
                    lastAimE = elev;
                }
                if (mc.options.keyAttack.isDown() && fireCooldown <= 0 && v.gunReloadLeft(gunIdx) == 0) {
                    HnaNetwork.sendToServer(new NavalPackets.Fire(v.getId()));
                    fireCooldown = 3;
                }
                return;
            }
            boolean up = mc.options.keyUp.isDown(), down = mc.options.keyDown.isDown();
            byte telegraph = (byte) ((up && !upWas ? 1 : 0) - (down && !downWas ? 1 : 0));
            upWas = up; downWas = down;
            byte rudder = (byte) ((mc.options.keyLeft.isDown() ? 1 : 0) - (mc.options.keyRight.isDown() ? 1 : 0));
            byte flags = 0;
            while (ANCHOR.consumeClick()) flags |= 1;
            while (HORN.consumeClick()) flags |= 2;
            byte depth = 0;
            while (DIVE.consumeClick()) depth++;
            while (SURFACE.consumeClick()) depth--;
            if (depth == 0 && (DIVE.isDown() || SURFACE.isDown())) {
                if (++diveHold % 5 == 0) depth = (byte) ((DIVE.isDown() ? 1 : 0) - (SURFACE.isDown() ? 1 : 0));
            } else if (!DIVE.isDown() && !SURFACE.isDown()) {
                diveHold = 0;
            }
            if (telegraph != 0 || rudder != lastRudder || flags != 0 || depth != 0 || (rudder != 0 && ++resend % 10 == 0)) {
                HnaNetwork.sendToServer(new NavalPackets.Helm(v.getId(), telegraph, rudder, flags, depth));
                lastRudder = rudder;
            }
        }
    }
}
