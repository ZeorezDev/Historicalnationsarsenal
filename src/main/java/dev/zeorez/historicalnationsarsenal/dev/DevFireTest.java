package dev.zeorez.historicalnationsarsenal.dev;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmLogic;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmStack;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Render/behaviour tests only. When the JVM is started with {@code -Dhna.devfire=<ticks>}, every living entity
 * tagged {@code hna_devfire} that holds a firearm fires it through the normal server path at that interval,
 * refilling its magazine when empty, and every firearm hit is logged. Does nothing in a normal game or server.
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class DevFireTest {
    private DevFireTest() {}

    private static final int INTERVAL = parse(System.getProperty("hna.devfire"));

    private static int parse(String s) {
        try { return s == null ? 0 : Math.max(5, Integer.parseInt(s.trim())); } catch (NumberFormatException e) { return 0; }
    }

    @SubscribeEvent
    public static void onTick(TickEvent.LevelTickEvent e) {
        if (INTERVAL == 0 || e.phase != TickEvent.Phase.END || !(e.level instanceof ServerLevel level)) return;
        if (level.getGameTime() % INTERVAL != 0) return;
        for (var ent : level.getAllEntities()) {
            if (!(ent instanceof LivingEntity shooter) || !shooter.getTags().contains("hna_devfire")) continue;
            var stack = shooter.getMainHandItem();
            if (!(stack.getItem() instanceof FirearmItem item) || item.type().equals("grenade")) continue;
            if (item.usesMagazine() && FirearmStack.ammo(stack) <= 0) FirearmStack.setAmmo(stack, item.magazine());
            boolean fired = FirearmLogic.tryFire(shooter, InteractionHand.MAIN_HAND, stack, item);
            HistoricalNationsArsenal.LOGGER.info("[HNA devfire] {} fired {}: {} (ammo {}, durability {}/{})",
                    shooter.getName().getString(), item.definition().id(), fired, FirearmStack.ammo(stack),
                    stack.getMaxDamage() - stack.getDamageValue(), stack.getMaxDamage());
        }
    }

    @SubscribeEvent
    public static void onHurt(LivingHurtEvent e) {
        if (INTERVAL == 0 || !e.getSource().is(FirearmLogic.FIREARM_DAMAGE)) return;
        HistoricalNationsArsenal.LOGGER.info("[HNA devfire] {} hit for {} by {}", e.getEntity().getName().getString(),
                e.getAmount(), e.getSource().getEntity() == null ? "?" : e.getSource().getEntity().getName().getString());
    }
}
