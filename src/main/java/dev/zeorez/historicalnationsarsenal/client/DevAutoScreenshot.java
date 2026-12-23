package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Development aid for render tests: when the JVM is started with {@code -Dhna.autoshot=<ticks>}, saves an
 * in-engine screenshot (screenshots/ folder) every that many ticks while a world is loaded. Does nothing
 * otherwise, so it never runs on players' clients.
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class DevAutoScreenshot {
    private static final int INTERVAL = parse(System.getProperty("hna.autoshot"));
    private static int ticks;

    private DevAutoScreenshot() {}

    private static int parse(String v) {
        try {
            return v == null ? 0 : Math.max(20, Integer.parseInt(v.trim()));
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (INTERVAL == 0 || event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            ticks = 0;
            if (Boolean.getBoolean("hna.loopback") && mc.screen instanceof net.minecraft.client.gui.screens.DisconnectedScreen)
                mc.stop();
            return;
        }
        ++ticks;
        if (Boolean.getBoolean("hna.loopback")) {
            if (ticks == 55 || ticks == 190) mc.player.connection.sendCommand("hna production");
            if (ticks == 240) HistoricalNationsArsenal.LOGGER.info("LOOPBACK GUI {} {}",mc.player.getName().getString(),
                    mc.screen instanceof ProductionScreen);
            if (ticks == 360) mc.stop();
        }
        if (Boolean.getBoolean("hna.factorypreview")) {
            if (ticks == 60) mc.player.connection.sendCommand("hna production");
            if (ticks == INTERVAL + 50) mc.stop();
        }
        if (Boolean.getBoolean("hna.techpreview")) {
            if (ticks == 40) mc.player.connection.sendCommand("hna technology");
            if (ticks == INTERVAL + 50) mc.stop();
        }
        if (Boolean.getBoolean("hna.vehiclepreview")) {
            if (ticks == 20) {
                boolean range = Boolean.getBoolean("hna.sovietRange");
                mc.options.hideGui = range;
                mc.options.setCameraType(range && !Boolean.getBoolean("hna.vehicledrive")
                        ? net.minecraft.client.CameraType.FIRST_PERSON : net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            }
            if (Boolean.getBoolean("hna.sovietRange") && Boolean.getBoolean("hna.vehicledrive")
                    && ticks >= 180 && ticks < 520 && ticks % 2 == 0) {
                Screenshot.grab(mc.gameDirectory, "range_" + ticks + ".png", mc.getMainRenderTarget(), msg -> {});
            }
            int end = INTERVAL * Integer.getInteger("hna.vehicleshots", 4) + 40;
            if (ticks == end) mc.stop();
            // dev-only fallback: a client seated in an MTS vehicle has been seen to ignore stop()
            if (ticks == end + 200) Runtime.getRuntime().halt(0);
        }
        if (ticks % INTERVAL != 0) return;
        Screenshot.grab(mc.gameDirectory, mc.getMainRenderTarget(),
                msg -> HistoricalNationsArsenal.LOGGER.info("[HNA dev] {}", msg.getString()));
    }
}
