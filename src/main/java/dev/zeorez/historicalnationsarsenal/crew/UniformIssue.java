package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.country.Commonwealth;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.compat.recruits.RecruitsCompat;
import dev.zeorez.historicalnationsarsenal.content.ContentCategory;
import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import dev.zeorez.historicalnationsarsenal.loadout.Loadout;
import dev.zeorez.historicalnationsarsenal.loadout.LoadoutService;
import dev.zeorez.historicalnationsarsenal.registry.clothing.ClothingItem;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/** Only transfer real stacks. Never recreate a citizen or modify an employment or military record. */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID)
public final class UniformIssue {
    private UniformIssue() {}

    // Called only after the crew panel has authorized and assigned this seat.
    static void crew(ServerPlayer player, Vehicle vehicle, Mob mob, int seat) {
        if (!vehicle.military() || vehicle.roles().get(seat).equals("passenger") || !RecruitsCompat.isSoldier(mob)) return;
        var nation = HncBridge.entityNation(mob);
        if (nation.isEmpty()) return;
        String profile = ProfileService.current(player.server,nation.get()).orElse("");
        if (!Commonwealth.strict(profile)) return;
        String prefix = Commonwealth.PROFILES.contains(profile) ? "gb_" : "su_";
        String kit = prefix + (vehicle.aircraft() ? "air_crew" : vehicle instanceof Sea ? "sea_crew" : "tank_crew");
        Loadout.byId(kit).ifPresent(loadout -> {
            // Keep deliberate custom outfits. The loadout command can explicitly replace them.
            if (loadout.slots().keySet().stream().anyMatch(s -> !mob.getItemBySlot(s).isEmpty())) return;
            // Automatic issue must never strip the assigning player's own worn uniform.
            boolean supplied = loadout.slots().values().stream().allMatch(id -> {
                var item = dev.zeorez.historicalnationsarsenal.registry.HnaItems.all().get(id).get();
                return player.getInventory().items.stream().anyMatch(stack -> stack.is(item));
            });
            if (!supplied || !LoadoutService.apply(player,mob,loadout).ok())
                player.displayClientMessage(Component.translatable("hna.su.crew.denied"),true);
        });
    }

    @SubscribeEvent
    public static void dress(PlayerInteractEvent.EntityInteract event) {
        if (event.getHand()!=InteractionHand.MAIN_HAND || !event.getEntity().isShiftKeyDown()
                || !(event.getTarget() instanceof Mob mob) || !(event.getItemStack().getItem() instanceof ClothingItem item)
                || !civilian(item) || !worker(mob)) return;
        event.setCancellationResult(InteractionResult.sidedSuccess(event.getLevel().isClientSide));
        event.setCanceled(true);
        if (event.getEntity() instanceof ServerPlayer player && !transfer(player,mob))
            player.displayClientMessage(Component.translatable("hna.su.work.denied"),true);
    }

    private static boolean civilian(ClothingItem item) {
        var d=item.definition();
        return Commonwealth.strict(d.country()) && (d.category()==ContentCategory.CIVILIAN_CLOTHING
                || d.category()==ContentCategory.INDUSTRIAL_CLOTHING);
    }

    private static boolean worker(Mob mob) {
        var key=ForgeRegistries.ENTITY_TYPES.getKey(mob.getType());
        return key!=null && key.getNamespace().equals("workers");
    }

    static boolean transfer(ServerPlayer player, Mob mob) {
        var stack=player.getMainHandItem();
        if (!(stack.getItem() instanceof ClothingItem item) || !civilian(item) || !worker(mob)
                || !mob.isAlive() || player.isSpectator() || mob.level()!=player.level() || mob.distanceToSqr(player)>36
                || !player.hasLineOfSight(mob) || !player.getUUID().equals(Personnel.owner(mob))
                || !mob.getPersistentData().hasUUID("HncCitizen") || !HncBridge.available()
                || HncBridge.historicalDate(player.server).filter(item.definition().availability()::availableOn).isEmpty()) return false;
        try {
            if (!Employment.allowed(player,mob,item)) return false;
        } catch (RuntimeException | LinkageError incompatible) { return false; }
        var slot=item.getEquipmentSlot();
        var old=mob.getItemBySlot(slot);
        if (old.is(item) || EnchantmentHelper.hasBindingCurse(old)) return false;
        var issued=stack.split(1);
        mob.setItemSlot(slot,issued);
        if (!old.isEmpty() && !player.getInventory().add(old)) player.drop(old,false);
        player.displayClientMessage(Component.translatable("hna.su.work.changed",issued.getHoverName(),mob.getDisplayName()),true);
        return true;
    }

    private static final class Employment {
        static boolean allowed(ServerPlayer player,Mob mob,ClothingItem item) {
            var citizen=dev.zeorez.historicalnations.population.PopulationMilitary.byEntity(player.server,mob.getUUID()).orElse(null);
            if (citizen==null || !citizen.id().equals(mob.getPersistentData().getUUID("HncCitizen"))
                    || !citizen.adult() || !citizen.employed() || !citizen.status().name().equals("LOADED")
                    || citizen.kind().name().equals("SOLDIER")) return false;
            var nation=dev.zeorez.historicalnations.core.WorldRegistry.get(player.server).getTownNation(citizen.town()).orElse(null);
            return nation!=null && ProfileService.current(player.server,nation.id())
                    .filter(profile -> Commonwealth.canIssue(item.definition(),profile)).isPresent() && HncBridge.playerNation(player.server,player.getUUID())
                    .filter(n -> n.id().equals(nation.id())).isPresent();
        }
    }
}
