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

    public static final KeyMapping RELOAD = new KeyMapping("key.historical_nations_arsenal.reload",
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_R, "key.categories.historical_nations_arsenal");

    private static long lastSeenShot;

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        var mc = Minecraft.getInstance();
        if (mc.player == null) return;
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
