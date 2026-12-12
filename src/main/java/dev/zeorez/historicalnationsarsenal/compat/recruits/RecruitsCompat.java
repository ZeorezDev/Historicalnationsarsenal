package dev.zeorez.historicalnationsarsenal.compat.recruits;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.common.Mod;

import java.util.Optional;
import java.util.UUID;

/**
 * Entry point to Villager Recruits. Recruits classes are referenced only from {@link RecruitsHooks}, which is loaded
 * after the mod has been detected, so HNA runs unchanged without Recruits.
 *
 * <p>What this integration does: existing Recruits soldiers get extra AI goals that let them use HNA firearms and
 * field equipment from their own inventory, and loadouts can dress and arm them. What it never does: create, convert
 * or replace soldiers, touch Recruits factions (HNC keeps them disabled), or change ownership, groups or commands.
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class RecruitsCompat {
    private RecruitsCompat() {}

    public static final String MODID = "recruits";
    private static volatile Boolean present;

    public static boolean present() {
        Boolean p = present;
        if (p == null) {
            boolean ok = false;
            if (ModList.get() != null && ModList.get().isLoaded(MODID)) {
                try { ok = RecruitsHooks.probe(); }
                catch (LinkageError | RuntimeException e) {
                    HistoricalNationsArsenal.LOGGER.error("[HNA] Villager Recruits is installed but its classes are incompatible: {}", e.toString());
                }
            }
            present = p = ok;
        }
        return p;
    }

    public static dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus recruits() {
        return dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus.detect(MODID, "hna.compat.role.recruits");
    }

    public static dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus workers() {
        return dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus.detect("workers", "hna.compat.role.workers");
    }

    public static String version() {
        return ModList.get().getModContainerById(MODID).map(c -> c.getModInfo().getVersion().toString()).orElse("-");
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide() || !present()) return;
        try { RecruitsHooks.attach(e.getEntity()); }
        catch (LinkageError | RuntimeException ex) { HistoricalNationsArsenal.LOGGER.error("[HNA] could not attach Recruits goals", ex); }
    }

    /** A Recruits soldier (not a worker or other non-combat unit). */
    public static boolean isSoldier(Entity e) { return present() && RecruitsHooks.isSoldier(e); }

    public static Optional<UUID> owner(Entity e) { return present() ? RecruitsHooks.owner(e) : Optional.empty(); }

    public static Optional<UUID> group(Entity e) { return present() ? RecruitsHooks.group(e) : Optional.empty(); }

    /** Puts a stack in an equipment slot the way Recruits does itself (entity slot and inventory mirror). Returns what it replaced. */
    public static ItemStack equip(LivingEntity soldier, net.minecraft.world.entity.EquipmentSlot slot, ItemStack stack) {
        return RecruitsHooks.equip(soldier, slot, stack);
    }

    /** Count of an item in the soldier's backpack slots. */
    public static int stored(LivingEntity soldier, net.minecraft.world.item.Item item) { return RecruitsHooks.stored(soldier, item); }

    /** Adds to the soldier's backpack slots; returns what did not fit. */
    public static ItemStack store(LivingEntity soldier, ItemStack stack) { return RecruitsHooks.store(soldier, stack); }
}
