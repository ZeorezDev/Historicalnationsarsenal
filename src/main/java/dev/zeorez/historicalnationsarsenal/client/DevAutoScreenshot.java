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
        if (mc.level == null || mc.player == null) { ticks = 0; return; }
        if (++ticks % INTERVAL != 0) return;
        Screenshot.grab(mc.gameDirectory, mc.getMainRenderTarget(),
                msg -> HistoricalNationsArsenal.LOGGER.info("[HNA dev] {}", msg.getString()));
    }
}
