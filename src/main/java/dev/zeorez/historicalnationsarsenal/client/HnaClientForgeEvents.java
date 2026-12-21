package dev.zeorez.historicalnationsarsenal.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import dev.zeorez.historicalnationsarsenal.network.ReloadPacket;
import dev.zeorez.historicalnationsarsenal.registry.equipment.EquipmentItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmStack;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ComputeFovModifierEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.lwjgl.glfw.GLFW;

/** Reload key, aiming zoom, binocular zoom and camera recoil (visual only; shots are resolved by the server). */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class HnaClientForgeEvents {
    private HnaClientForgeEvents() {}

    @SubscribeEvent
    public static void factoryButton(net.minecraftforge.client.event.ScreenEvent.Init.Post event) {
        var screen = event.getScreen();
        if (!screen.getClass().getName().equals("dev.zeorez.historicalnations.client.FactoryManagementScreen")) return;
        // HNC 14.2.1 exposes no public snapshot getter. Only read its ID. Server rechecks report permission.
        try {
            var field = screen.getClass().getDeclaredField("snap");
            field.setAccessible(true);
            Object snapshot = field.get(screen);
            var id = (java.util.UUID)snapshot.getClass().getMethod("factoryId").invoke(snapshot);
            int right = (screen.width + Math.min(760,screen.width-16))/2;
            int top = (screen.height - Math.min(410,screen.height-14))/2;
            var label = net.minecraft.network.chat.Component.translatable("hna.line.title");
            event.addListener(net.minecraft.client.gui.components.Button.builder(
                    net.minecraft.network.chat.Component.literal("+"),
                    b -> HnaNetwork.sendToServer(new dev.zeorez.historicalnationsarsenal.network.ProductionRequest(id)))
                    .tooltip(net.minecraft.client.gui.components.Tooltip.create(label))
                    .bounds(right-128,top+5,18,16).build());
        } catch (ReflectiveOperationException | RuntimeException ex) {
            HistoricalNationsArsenal.LOGGER.warn("Factory screen API changed, use /hna production",ex);
        }
    }

    public static final KeyMapping RELOAD = new KeyMapping("key.historical_nations_arsenal.reload",
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_R, "key.categories.historical_nations_arsenal");

    public static final KeyMapping MAIN = new KeyMapping("key.hna.main", GLFW.GLFW_KEY_V, "key.categories.historical_nations_arsenal");
    public static final KeyMapping COAX = new KeyMapping("key.hna.coax", GLFW.GLFW_KEY_B, "key.categories.historical_nations_arsenal");

    @SubscribeEvent
    public static void shake(net.minecraftforge.client.event.ViewportEvent.ComputeCameraAngles event) {
        if (net.minecraftforge.fml.ModList.get().isLoaded("mts")) TankVisuals.shake(event);
    }

    private static long lastSeenShot;
    private static float previousAim, currentAim;

    public static float aim(float partialTick) {
        return net.minecraft.util.Mth.lerp(partialTick, previousAim, currentAim);
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        var mc = Minecraft.getInstance();
        if (net.minecraftforge.fml.ModList.get().isLoaded("mts")) TankVisuals.tick(mc);
        if (mc.player == null) { previousAim = currentAim = 0; return; }
        previousAim = currentAim;
        var hand = mc.player.getMainHandItem();
        boolean aiming = mc.player.isCrouching() && hand.getItem() instanceof FirearmItem
                && !FirearmStack.reloading(hand);
        currentAim = net.minecraft.util.Mth.clamp(currentAim + (aiming ? .2f : -.25f), 0, 1);
        while (RELOAD.consumeClick()) {
            if (mc.player.getMainHandItem().getItem() instanceof FirearmItem || mc.player.getOffhandItem().getItem() instanceof FirearmItem)
                HnaNetwork.sendToServer(new ReloadPacket());
        }
        ItemStack held = mc.player.getMainHandItem();
        if (held.getItem() instanceof FirearmItem f) {
            long shot = FirearmStack.lastShot(held);
            if (shot != lastSeenShot) {
                if (lastSeenShot != 0 && shot > lastSeenShot) {
                    float kick = (float) f.values().getDouble("recoil", 1.0) * (mc.player.isCrouching() ? 0.5f : 1f);
                    mc.player.setXRot(mc.player.getXRot() - kick);
                    mc.player.setYRot(mc.player.getYRot() + (mc.player.getRandom().nextFloat() - 0.5f) * kick * 0.5f);
                }
                lastSeenShot = shot;
            }
        } else lastSeenShot = 0;
    }

    @SubscribeEvent
    public static void onFov(ComputeFovModifierEvent e) {
        var p = e.getPlayer();
        ItemStack using = p.getUseItem();
        if (p.isUsingItem() && using.getItem() instanceof EquipmentItem eq && eq.function().equals("binoculars")) {
            e.setNewFovModifier((float) eq.values().getDouble("zoom", 0.25));
            return;
        }
        if (p.isCrouching() && p.getMainHandItem().getItem() instanceof FirearmItem f) {
            float zoom = (float) f.values().getDouble("zoom", 0.85);
            e.setNewFovModifier(e.getNewFovModifier() * zoom);
        }
    }
}
