package dev.zeorez.historicalnationsarsenal.industry;

import com.simibubi.create.content.kinetics.deployer.DeployerBlockEntity;
import com.simibubi.create.content.kinetics.deployer.DeployerApplicationRecipe;
import com.simibubi.create.content.kinetics.deployer.DeployerRecipeSearchEvent;
import com.simibubi.create.content.processing.recipe.ProcessingRecipeBuilder;
import dev.zeorez.historicalnations.TerritoryConfig;
import dev.zeorez.historicalnations.compat.create.*;
import dev.zeorez.historicalnations.core.WorldRegistry;
import dev.zeorez.historicalnations.industry.FactoryRegistry;
import dev.zeorez.historicalnations.property.PropertyBook;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.technology.Technology;
import dev.zeorez.historicalnationsarsenal.network.ProductionRequest;
import dev.zeorez.historicalnationsarsenal.network.ProductionSnapshot;
import com.simibubi.create.content.logistics.depot.DepotBlockEntity;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.*;

/** Loaded only with the supported Create and HNC APIs present. */
public final class FactoryLine {
    private FactoryLine() {}
    private static final Map<ProductionPlan, DeployerApplicationRecipe> RECIPES = new HashMap<>();

    public static void install() {
        MinecraftForge.EVENT_BUS.addListener(FactoryLine::search);
        ProductionRequest.installed = true;
    }

    /** Read only the selected HNC factory, and never load chunks to produce a report. */
    public static ProductionSnapshot snapshot(ServerPlayer player, UUID id) {
        var level = player.serverLevel();
        var world = WorldRegistry.get(player.server);
        var f = id.equals(ProductionRequest.HERE) ? factory(level, player.blockPosition()) : world.industry.factories.get(id);
        if (f == null || (!player.hasPermissions(3)
                && !f.hasPermission(world, player.getUUID(), FactoryRegistry.Permission.VIEW_PRODUCTION_REPORTS))) return null;
        var nation = world.getTownNation(f.town).orElse(null);
        var viewer = world.getPlayerNation(player.getUUID()).orElse(null);
        if (!player.hasPermissions(3) && nation != null && viewer != null
                && TerritoryConfig.INDUSTRY_WAR_RESTRICT_ENEMY_INFO.get()
                && world.wars.findOngoingWarBetween(viewer.id(),nation.id(),false).isPresent()) return null;
        Map<String,String> access = new HashMap<>();
        for (var plan : ProductionPlan.ALL) {
            if (!plan.supports(f.sector.name())) continue;
            var right = nation == null ? Technology.Access.LOCKED
                    : Technology.production(player.server, nation.id(), plan.product());
            access.put(plan.product(), right.name().toLowerCase(Locale.ROOT));
        }
        Set<String> bases = new HashSet<>(), fittings = new HashSet<>(), paired = new HashSet<>();
        int powered = 0;
        for (var record : f.machines.values()) {
            if (!"create:deployer".equals(record.blockId) || !level.dimension().location().toString().equals(record.dimension)) continue;
            var pos = new BlockPos(record.x, record.y, record.z);
            if (!level.isLoaded(pos) || !(level.getBlockEntity(pos) instanceof DeployerBlockEntity d)
                    || d.getSpeed() == 0 || factory(level,pos) != f || !authorized(level,d,f)) continue;
            powered++;
            var held = d.getPlayer() == null ? ItemStack.EMPTY : d.getPlayer().getMainHandItem();
            var input = level.getBlockEntity(pos.below(2)) instanceof DepotBlockEntity depot
                    ? depot.getHeldItem() : ItemStack.EMPTY;
            String base = key(input), fitting = key(held);
            if (!base.isEmpty()) bases.add(base);
            if (!fitting.isEmpty()) fittings.add(fitting);
            var recipe = ProductionPlan.find(base, fitting);
            if (recipe != null) paired.add(recipe.product());
        }
        String status = !enabled() ? "disabled" : f.suspended ? "suspended" : access.isEmpty() ? "sector"
                : nation == null ? "nation" : powered == 0 ? "offline" : "online";
        return new ProductionSnapshot(f.id,f.name,f.total(),status,powered,access,bases,fittings,paired);
    }

    private static String key(ItemStack stack) {
        return stack.isEmpty() || stack.hasTag() ? "" : ForgeRegistries.ITEMS.getKey(stack.getItem()).toString();
    }

    static FactoryRegistry.Factory factory(ServerLevel level, BlockPos pos) {
        if (!level.isLoaded(pos)) return null;
        var server = level.getServer();
        var parcel = PropertyBook.effectiveParcel(server, level.dimension().location(), pos).orElse(null);
        if (parcel == null || !"INDUSTRIAL".equals(parcel.type())) return null;
        var world = WorldRegistry.get(server);
        var f = world.industry.at(parcel);
        return f != null && f.valid(world, parcel) ? f : null;
    }

    static boolean enabled() {
        return HnaConfig.INDUSTRIAL_PRODUCTION.get() && TerritoryConfig.CREATE_INTEGRATION_ENABLED.get()
                && TerritoryConfig.INDUSTRY_FACTORIES_ENABLED.get() && TerritoryConfig.INDUSTRY_ENABLE_PRODUCTION_TRACKING.get();
    }

    static boolean authorized(ServerLevel level, DeployerBlockEntity machine, FactoryRegistry.Factory f) {
        var pos = machine.getBlockPos();
        var owner = CreateMachineOwnership.readStampedOwner(machine);
        if (!enabled() || f == null || owner == null || machine.isVirtual()
                || machine.getBlockState().getValue(BlockStateProperties.FACING) != Direction.DOWN
                || level.getBlockEntity(pos) != machine) return false;
        var world = WorldRegistry.get(level.getServer());
        if (!f.hasPermission(world, owner, FactoryRegistry.Permission.OPERATE_MACHINES)
                || world.industry.factoryOwningMachine(FactoryRegistry.machineKey(level.dimension().location(), pos)) != f
                || !CreateProtectionLogic.canStationaryMachineProcess(level, pos, machine, true)) return false;
        var target = pos.below(2);
        return factory(level, target) == f
                && CreateProtectionLogic.canActorPerformAt(level, target, owner, "INTERACT", level.getBlockState(target));
    }

    /** The controller must belong to a live industrial parcel. Check on every use, including launch. */
    public static UUID dockAccess(ServerPlayer player, BlockPos pos, String product) {
        var level = player.serverLevel();
        var f = factory(level, pos);
        var world = WorldRegistry.get(player.server);
        if (!enabled() || f == null || f.suspended ||
            !f.hasPermission(world, player.getUUID(), FactoryRegistry.Permission.OPERATE_MACHINES)
            || !CreateProtectionLogic.canActorPerformAt(level,pos,player.getUUID(),"INTERACT",level.getBlockState(pos)))
            return null;
        if (product == null) return f.id;
        var plan = ProductionPlan.ALL.stream().filter(p -> p.product().equals(product)).findFirst().orElse(null);
        var nation = world.getTownNation(f.town).orElse(null);
        if (nation == null || plan == null || !plan.supports(f.sector.name())
            || !Technology.production(player.server,nation.id(),product).allowed()) return null;
        if ("MILITARY".equals(plan.sector()) && !dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge
            .canCommandMilitary(player.server,nation.id(),player.getUUID())) return null;
        for (var record : f.machines.values()) {
            if (!"create:deployer".equals(record.blockId) || !level.dimension().location().toString().equals(record.dimension)) continue;
            var machine = new BlockPos(record.x,record.y,record.z);
            if (level.isLoaded(machine) && level.getBlockEntity(machine) instanceof DeployerBlockEntity d
                    && d.getSpeed()!=0 && authorized(level,d,f)) return f.id;
        }
        return null;
    }

    public static boolean launchArea(ServerPlayer player, BlockPos pos, UUID yard) {
        var level=player.serverLevel();
        if (!level.isLoaded(pos) || dev.zeorez.historicalnations.war.WarProtection.isInsideAnyFlagNoBuildZone(
                WorldRegistry.get(player.server),level.dimension().location(),pos)) return false;
        var f=factory(level,pos);
        return f!=null && f.id.equals(yard)
            ? CreateProtectionLogic.canActorPerformAt(level,pos,player.getUUID(),"INTERACT",level.getBlockState(pos))
            : dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge.canAssemble(level,pos,player.getUUID());
    }

    private static void search(DeployerRecipeSearchEvent event) {
        var machine = event.getBlockEntity();
        if (!(machine.getLevel() instanceof ServerLevel level) || !level.getServer().isSameThread()
                || !event.shouldAddRecipeWithPriority(40) || !enabled()) return;
        ItemStack base = event.getInventory().getItem(0), fitting = event.getInventory().getItem(1);
        if (base.isEmpty() || fitting.isEmpty() || base.hasTag() || fitting.hasTag()) return;
        var plan = ProductionPlan.find(ForgeRegistries.ITEMS.getKey(base.getItem()).toString(),
                ForgeRegistries.ITEMS.getKey(fitting.getItem()).toString());
        if (plan == null) return;
        // Create calls getRecipe again on the activation tick. Never cache an authorization.
        var f = factory(level, machine.getBlockPos());
        if (f == null || !plan.supports(f.sector.name()) || !authorized(level, machine, f)) return;
        var nation = WorldRegistry.get(level.getServer()).getTownNation(f.town).orElse(null);
        if (nation == null || !Technology.production(level.getServer(), nation.id(), plan.product()).allowed()) return;
        event.addRecipe(() -> Optional.of(RECIPES.computeIfAbsent(plan, p ->
                new ProcessingRecipeBuilder<>(DeployerApplicationRecipe::new,
                        ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "industry/" + p.product()))
                        .require(base.getItem()).require(fitting.getItem())
                        .output(HnaItems.all().get(p.product()).get()).build())), 40);
    }
}
