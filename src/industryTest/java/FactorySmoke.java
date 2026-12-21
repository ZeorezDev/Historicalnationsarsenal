package dev.zeorez.historicalnationsarsenal.industry;

import com.mojang.authlib.GameProfile;
import com.simibubi.create.content.kinetics.deployer.DeployerBlockEntity;
import com.simibubi.create.content.logistics.depot.DepotBlockEntity;
import com.simibubi.create.content.processing.basin.BasinBlockEntity;
import com.simibubi.create.content.processing.basin.BasinRecipe;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.fluids.capability.IFluidHandler;
import net.minecraft.world.level.material.Fluids;
import dev.zeorez.historicalnations.compat.create.*;
import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnations.industry.FactoryRegistry;
import dev.zeorez.historicalnations.integration.TownTerritories;
import dev.zeorez.historicalnations.property.PropertyBook;
import dev.zeorez.historicalnationsarsenal.country.NationEquipmentProfiles;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import java.util.*;
import net.minecraft.core.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

@Mod.EventBusSubscriber(modid="historical_nations_arsenal")
public final class FactorySmoke {
    @SubscribeEvent
    public static void clientTest(net.minecraftforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent e) {
        if (!Boolean.getBoolean("hna.loopback") || !(e.getEntity() instanceof ServerPlayer player)
                || !player.server.getWorldData().getLevelName().equals("industry06")
                || !"127.0.0.1".equals(player.server.getLocalIp())) return;
        var w = WorldRegistry.get(player.server);
        var f = w.industry.findByNameOrId("Mill1");
        if (f == null || f.machines.isEmpty()) return;
        var m = f.machines.values().iterator().next();
        player.setGameMode(net.minecraft.world.level.GameType.CREATIVE);
        player.getAbilities().flying=true;
        player.onUpdateAbilities();
        player.teleportTo(m.x+2.5,m.y,m.z+0.5);
        if ("MillAuditor".equals(player.getGameProfile().getName()))
            f.staff.put(player.getUUID(),FactoryRegistry.Role.ACCOUNTANT);
        System.out.println("LOOPBACK REPORT "+player.getGameProfile().getName()+" "+(FactoryLine.snapshot(player,f.id)!=null));
    }
    @SubscribeEvent
    public static void preview(net.minecraftforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent e) {
        if (!Boolean.getBoolean("hna.factorypreview") || !(e.getEntity() instanceof ServerPlayer player)
                || !player.server.isSingleplayer() || !player.server.getWorldData().getLevelName().equals("industry06")) return;
        var factories = WorldRegistry.get(player.server).industry.factories;
        for (var f : factories.values()) {
            if (f.machines.isEmpty()) continue;
            f.staff.put(player.getUUID(), FactoryRegistry.Role.ACCOUNTANT);
            var m = f.machines.values().iterator().next();
            player.setInvulnerable(true);
            player.setNoGravity(true);
            player.teleportTo(m.x+2.5,m.y,m.z+0.5);
            break;
        }
    }
    static void check(boolean ok, String reason) {
        if (!ok) throw new AssertionError(reason);
    }
    static Object field(Object o, String name) throws Exception {
        var f = o.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(o);
    }
    @SubscribeEvent
    public static void run(ServerStartedEvent event) {
        var s = event.getServer();
        if (!Boolean.getBoolean("hna.test06") || !s.getWorldData().getLevelName().equals("industry06")) return;
        try {
            var level = s.overworld();
            var w = WorldRegistry.get(s);
            UUID actor = UUID.randomUUID(), town = UUID.randomUUID();
            var user = new FakePlayer(level,new GameProfile(actor,"MillOwner"));
            int n = w.nations().size()+1;
            var pos = new BlockPos(8 + n*16, 160, 8);
            user.setPos(pos.getX(),160,8);
            var loc = new Territory.Location(level.dimension().location(),pos.getX()>>4,0);
            var claim = TownTerritories.class.getDeclaredMethod("claimInOpac", ServerPlayer.class, UUID.class, Territory.Location.class);
            claim.setAccessible(true);
            int index = (int)claim.invoke(new TownTerritories(s),user,town,loc);
            var ctor = Geography.Founding.class.getDeclaredConstructor(int.class,String.class);
            ctor.setAccessible(true);
            w.createTownWithTerritory(town,actor,ctor.newInstance(n,"Mill"+n),loc,new Territory(town,actor,index));
            var nation = w.createNation(actor,"Textiles"+n);
            Object parcel = field(((Map<?,?>)field(w.properties,"plots")).get(loc),"land");
            var kind = parcel.getClass().getDeclaredField("kind");
            kind.setAccessible(true);
            kind.set(parcel,Arrays.stream(kind.getType().getEnumConstants()).filter(k -> k.toString().equals("INDUSTRIAL")).findFirst().orElseThrow());
            var view = PropertyBook.effectiveParcel(s,loc.dimension(),pos).orElseThrow();
            var f = new FactoryRegistry.Factory(UUID.randomUUID(),town,town,FactoryRegistry.Ownership.MUNICIPAL,
                    "Mill"+n,System.currentTimeMillis(),new CompoundTag());
            f.sector = FactoryRegistry.Sector.TEXTILE;
            w.industry.link(f,view);
            level.setBlockAndUpdate(pos.below(2),ForgeRegistries.BLOCKS.getValue(ResourceLocation.parse("create:depot")).defaultBlockState());
            level.setBlockAndUpdate(pos,ForgeRegistries.BLOCKS.getValue(ResourceLocation.parse("create:deployer"))
                    .defaultBlockState().setValue(BlockStateProperties.FACING,Direction.DOWN));
            var d = (DeployerBlockEntity)level.getBlockEntity(pos);
            var depot = (DepotBlockEntity)level.getBlockEntity(pos.below(2));
            d.initialize();
            depot.initialize();
            d.setSpeed(32);
            CreateMachineOwnership.stampPlacement(level,pos,d,actor,f.id);
            CreateMachineTracker.indexMachineAt(level,pos,d.getBlockState(),d,actor);
            check(FactoryLine.authorized(level,d,f),"factory permission / machine index " + f.machines.size());
            var sheet = ForgeRegistries.ITEMS.getValue(ResourceLocation.parse("create:iron_sheet"));
            d.getPlayer().setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(sheet,2));
            var wool = new ItemStack(Items.BROWN_WOOL);
            check(d.getRecipe(wool)==null,"foreign unlicensed");
            NationEquipmentProfiles.get(s).set(nation.id(),"germany",actor,"1936-01-01");
            check(d.getRecipe(new ItemStack(Items.BLUE_WOOL))==null,"future 1945");
            check(d.getRecipe(wool)!=null,"domestic 1936");
            var report = FactoryLine.snapshot(user,f.id);
            check(report!=null && report.powered()==1 && "domestic".equals(report.access().get("de_farm_smock")),"report");
            var outsider = new FakePlayer(level,new GameProfile(UUID.randomUUID(),"Visitor"));
            check(FactoryLine.snapshot(outsider,f.id)==null,"private report");
            CreateMachineOwnership.stampPlacement(level,pos,d,outsider.getUUID(),f.id);
            check(d.getRecipe(wool)==null,"unapproved operator");
            CreateMachineOwnership.stampPlacement(level,pos,d,actor,f.id);
            f.sector=FactoryRegistry.Sector.FOOD;
            check(d.getRecipe(wool)==null,"wrong sector");
            f.sector=FactoryRegistry.Sector.TEXTILE;
            f.suspended=true;
            check(d.getRecipe(wool)==null,"suspended");
            f.suspended=false;
            check(f.total()==0,"recipe previews counted");
            depot.setHeldItem(wool);
            check(FactoryLine.snapshot(user,f.id).paired().contains("de_farm_smock"),"paired inputs");
            depot.tick();
            f.suspended=true;
            for(int i=0;i<25;i++) {d.setSpeed(32); depot.tick(); d.tick();}
            check(f.total()==0 && depot.getHeldItem().is(Items.BROWN_WOOL)
                    && d.getPlayer().getMainHandItem().getCount()==2,"suspension preserved inputs");
            f.suspended=false;
            for (int i=0;i<80 && f.total()==0;i++) { d.setSpeed(32); depot.tick(); d.tick(); }
            System.out.println("FACTORY actual " + depot.getHeldItem()+" / "+ d.getPlayer().getMainHandItem()+" / "+f.total());
            check(f.total()==1,"counter");
            check(d.getPlayer().getMainHandItem().getCount()==1,"fitting consumed");
            check(depot.getHeldItem().is(HnaItems.all().get("de_farm_smock").get()),"depot result");
            var basinPos = pos.offset(2,-2,0);
            level.setBlockAndUpdate(basinPos,ForgeRegistries.BLOCKS.getValue(ResourceLocation.parse("create:basin")).defaultBlockState());
            var basin = (BasinBlockEntity)level.getBlockEntity(basinPos);
            basin.initialize();
            for (var plan : ProductionPlan.ALL) {
                if (!plan.base().endsWith("_wool")) continue;
                var recipeId = ResourceLocation.parse("historical_nations_arsenal:textiles/"+plan.base().substring(10));
                check(s.getRecipeManager().byKey(recipeId).isPresent(),"missing "+recipeId);
            }
            var mix = s.getRecipeManager().byKey(ResourceLocation.parse("historical_nations_arsenal:textiles/brown_wool")).orElseThrow();
            basin.inputInventory.setStackInSlot(0,new ItemStack(Items.STRING,4));
            basin.inputInventory.setStackInSlot(1,new ItemStack(Items.BROWN_DYE));
            check(!BasinRecipe.match(basin,mix),"dry basin");
            var tank=basin.inputTank.getCapability().orElseThrow(IllegalStateException::new);
            tank.fill(new FluidStack(Fluids.WATER,250),IFluidHandler.FluidAction.EXECUTE);
            check(BasinRecipe.match(basin,mix),"mixing inputs");
            check(f.total()==1,"mix simulation counted");
            check(BasinRecipe.apply(basin,mix),"mixing cycle");
            check(basin.inputInventory.getStackInSlot(0).isEmpty() && basin.inputInventory.getStackInSlot(1).isEmpty()
                    && tank.getFluidInTank(0).isEmpty(),"mix consumption");
            check(basin.getOutputInventory().getStackInSlot(0).is(Items.BROWN_WOOL),"mix output");
            check(f.total()==2,"mix accounting");
            System.out.println("BASIN PASS");
            f.sector=FactoryRegistry.Sector.MACHINERY;
            check(d.getRecipe(new ItemStack(Items.BROWN_WOOL))==null,"machinery sector accepted clothing");
            check(d.getRecipe(new ItemStack(Items.STICK))!=null,"missing engineering recipe");
            check(FactoryLine.snapshot(user,f.id).access().size()==5,"engineering report");
            f.sector=FactoryRegistry.Sector.GENERAL;
            check(FactoryLine.snapshot(user,f.id).access().size()==dev.zeorez.historicalnationsarsenal.industry.ProductionPlan.EXPECTED,"general report");
            int checked=0;
            for(var plan:ProductionPlan.ALL) {
                var substrate = ForgeRegistries.ITEMS.getValue(ResourceLocation.parse(plan.base()));
                var fitting = ForgeRegistries.ITEMS.getValue(ResourceLocation.parse(plan.fitting()));
                check(substrate!=null && fitting!=null && substrate!=Items.AIR && fitting!=Items.AIR,"missing ingredient");
                d.getPlayer().setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(fitting));
                var recipe=d.getRecipe(new ItemStack(substrate));
                if (dev.zeorez.historicalnationsarsenal.technology.Technology.production(s,nation.id(),plan.product()).allowed()) {
                    check(recipe!=null && recipe.getResultItem(level.registryAccess()).is(HnaItems.all().get(plan.product()).get()),plan.product());
                } else check(recipe==null,"calendar "+plan.product());
                checked++;
            }
            check(f.total()==2,"lookups generated production");
            System.out.println("RECIPE SEARCH PASS "+checked);
            System.out.println("FACTORY PASS");
        } catch (Throwable t) {
            System.err.println("FACTORY FAIL");
            t.printStackTrace();
        }
    }
}
