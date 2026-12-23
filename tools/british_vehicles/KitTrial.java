package dev.zeorez.historicalnationsarsenal.crew;

import com.mojang.authlib.GameProfile;
import com.simibubi.create.content.kinetics.deployer.DeployerBlockEntity;
import com.simibubi.create.content.logistics.depot.DepotBlockEntity;
import dev.zeorez.historicalnations.compat.create.*;
import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnations.industry.FactoryRegistry;
import dev.zeorez.historicalnations.integration.TownTerritories;
import dev.zeorez.historicalnations.property.PropertyBook;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.client.VehicleHelpScreen;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.country.NationEquipmentProfiles;
import dev.zeorez.historicalnationsarsenal.industry.ProductionPlan;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.technology.*;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.WrapperWorld;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import net.minecraft.client.*;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.*;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import java.time.LocalDate;
import java.util.*;

/** Phase II client check: British kits in a real Create factory, creative tabs, tooltips and the help page. */
@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID)
public final class KitTrial {
    static int ticks;
    static final String[] TABS={"cars","utility","trucks","dominion","buses","bikes","farm","emergency","trailers"};
    static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    static void log(String s,Object... a){HistoricalNationsArsenal.LOGGER.info("[kit] "+s,a);}
    static Object field(Object o,String n)throws Exception{var f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
    static Item item(String id){return ForgeRegistries.ITEMS.getValue(ResourceLocation.parse(id));}

    @SubscribeEvent public static void client(TickEvent.ClientTickEvent e){
        if(e.phase!=TickEvent.Phase.END)return;
        var mc=Minecraft.getInstance();
        if(mc.level==null||mc.player==null)return;
        ticks++;
        try{
            boolean tr=mc.options.languageCode.equals("tr_tr");
            if(ticks==60&&!tr){
                var s=mc.getSingleplayerServer();
                s.submit(()->{try{factory(s);log("FACTORY PASS");}catch(Throwable t){HistoricalNationsArsenal.LOGGER.error("[kit] FAIL factory",t);}}).join();
            }
            if(ticks==80)tabs(mc);
            int k=ticks-90;
            if(k>=0&&k<TABS.length*8){
                var tab=tab(TABS[k/8]);
                if(k%8==0)open(mc,tab);
                if(k%8==3)point(mc,k/8==0?0:2);
                if(k%8==7)Screenshot.grab(mc.gameDirectory,"tab_"+mc.options.languageCode+"_"+TABS[k/8]+".png",mc.getMainRenderTarget(),m->{});
            }
            if(k==TABS.length*8+4)mc.setScreen(new VehicleHelpScreen());
            if(k==TABS.length*8+8)mc.screen.mouseScrolled(100,100,-9);
            if(k>TABS.length*8+8&&k<TABS.length*8+16)mc.screen.mouseScrolled(100,100,-1);
            if(k==TABS.length*8+20)Screenshot.grab(mc.gameDirectory,"help_"+mc.options.languageCode+".png",mc.getMainRenderTarget(),m->{});
            if(k==TABS.length*8+30){log("FINISHED");Runtime.getRuntime().halt(0);}
        }catch(Throwable t){HistoricalNationsArsenal.LOGGER.error("[kit] FAIL client",t);Runtime.getRuntime().halt(1);}
    }
    static CreativeModeTab tab(String n){return BuiltInRegistries.CREATIVE_MODE_TAB.get(new ResourceLocation(HistoricalNationsArsenal.MODID,"gb_vehicles_"+n));}
    static void open(Minecraft mc,CreativeModeTab tab)throws Exception{
        if(!(mc.screen instanceof CreativeModeInventoryScreen))mc.setScreen(new CreativeModeInventoryScreen(mc.player,mc.level.enabledFeatures(),false));
        var screen=(CreativeModeInventoryScreen)mc.screen;
        var pages=CreativeModeInventoryScreen.class.getDeclaredField("pages");pages.setAccessible(true);
        for(Object p:(List<?>)pages.get(screen))if(((net.minecraftforge.client.gui.CreativeTabsScreenPage)p).getVisibleTabs().contains(tab))screen.setCurrentPage((net.minecraftforge.client.gui.CreativeTabsScreenPage)p);
        check(screen.getCurrentPage().getVisibleTabs().contains(tab),"tab not on a page");
        var m=CreativeModeInventoryScreen.class.getDeclaredMethod("selectTab",CreativeModeTab.class);m.setAccessible(true);m.invoke(screen,tab);
    }
    /** Rests the pointer on the first row so the tooltip is part of the picture. */
    static void point(Minecraft mc,int slot)throws Exception{
        double g=mc.getWindow().getGuiScale();var s=(CreativeModeInventoryScreen)mc.screen;
        double x=(s.getGuiLeft()+17+slot*18)*g,y=(s.getGuiTop()+26)*g;
        for(var v:Map.of("xpos",x,"ypos",y).entrySet()){var f=MouseHandler.class.getDeclaredField(v.getKey());f.setAccessible(true);f.setDouble(mc.mouseHandler,v.getValue());}
    }
    static void tabs(Minecraft mc)throws Exception{
        mc.setScreen(new CreativeModeInventoryScreen(mc.player,mc.level.enabledFeatures(),false));
        int kits=0,cars=0;var seen=new HashSet<Item>();
        for(String n:TABS){
            var t=tab(n);check(t!=null&&CreativeModeTabs.tabs().contains(t),"missing tab "+n);
            check(!t.getDisplayName().getString().contains("itemGroup"),"unnamed "+n);
            int a=0,b=0;
            for(var st:t.getDisplayItems()){
                check(seen.add(st.getItem()),"twice "+st);
                check(CreativeModeTabs.searchTab().contains(st),"not searchable "+st);
                String id=ForgeRegistries.ITEMS.getKey(st.getItem()).toString(),name=st.getHoverName().getString();
                check(!name.contains("gb_")&&!name.contains("item."),"untranslated "+id+" "+name);
                var lines=st.getTooltipLines(mc.player,TooltipFlag.NORMAL);
                for(var l:lines)check(!l.getString().contains("hna.")&&!l.getString().contains("historical_nations_arsenal."),id+" tooltip "+l.getString());
                if(id.startsWith("mts:"))b++;else{a++;check(lines.size()>=5,"thin tooltip "+id);}
            }
            log("tab {} \"{}\" kits {} vehicles {}",n,t.getDisplayName().getString(),a,b);check(a==b&&a>0,"kits and vehicles differ in "+n);kits+=a;cars+=b;
        }
        check(kits==127&&cars==127,"totals "+kits+" "+cars);
        log("TABS PASS {} {}",mc.options.languageCode,kits);
    }

    static void factory(net.minecraft.server.MinecraftServer s)throws Exception{
        var level=s.overworld();var w=WorldRegistry.get(s);
        UUID actor=UUID.randomUUID(),town=UUID.randomUUID();
        var user=new FakePlayer(level,new GameProfile(actor,"MillOwner"));
        int n=w.nations().size()+1;var pos=new BlockPos(8+n*16,160,8);user.setPos(pos.getX(),160,8);
        var loc=new Territory.Location(level.dimension().location(),pos.getX()>>4,0);
        var claim=TownTerritories.class.getDeclaredMethod("claimInOpac",ServerPlayer.class,UUID.class,Territory.Location.class);claim.setAccessible(true);
        int index=(int)claim.invoke(new TownTerritories(s),user,town,loc);
        var ctor=Geography.Founding.class.getDeclaredConstructor(int.class,String.class);ctor.setAccessible(true);
        w.createTownWithTerritory(town,actor,ctor.newInstance(n,"Mill"+n),loc,new Territory(town,actor,index));
        var nation=w.createNation(actor,"Motors"+n);
        Object parcel=field(((Map<?,?>)field(w.properties,"plots")).get(loc),"land");
        var kind=parcel.getClass().getDeclaredField("kind");kind.setAccessible(true);
        kind.set(parcel,Arrays.stream(kind.getType().getEnumConstants()).filter(q->q.toString().equals("INDUSTRIAL")).findFirst().orElseThrow());
        var view=PropertyBook.effectiveParcel(s,loc.dimension(),pos).orElseThrow();
        var f=new FactoryRegistry.Factory(UUID.randomUUID(),town,town,FactoryRegistry.Ownership.MUNICIPAL,"Mill"+n,System.currentTimeMillis(),new net.minecraft.nbt.CompoundTag());
        f.sector=FactoryRegistry.Sector.GENERAL;w.industry.link(f,view);
        level.setBlockAndUpdate(pos.below(2),ForgeRegistries.BLOCKS.getValue(ResourceLocation.parse("create:depot")).defaultBlockState());
        level.setBlockAndUpdate(pos,ForgeRegistries.BLOCKS.getValue(ResourceLocation.parse("create:deployer")).defaultBlockState().setValue(BlockStateProperties.FACING,Direction.DOWN));
        var d=(DeployerBlockEntity)level.getBlockEntity(pos);var depot=(DepotBlockEntity)level.getBlockEntity(pos.below(2));
        d.initialize();depot.initialize();d.setSpeed(32);
        CreateMachineOwnership.stampPlacement(level,pos,d,actor,f.id);CreateMachineTracker.indexMachineAt(level,pos,d.getBlockState(),d,actor);
        var plans=ProductionPlan.ALL.stream().filter(p->{var c=ContentRegistry.catalog().definitions().get(p.product());return c!=null&&c.gameplay().getString("mts_item","").startsWith("hna_gb.");}).toList();
        check(plans.size()==127,"plans "+plans.size());
        var one=plans.stream().filter(p->p.product().equals("gb_bedford_oy")).findFirst().orElseThrow();
        d.getPlayer().setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(item(one.fitting()),2));
        check(d.getRecipe(new ItemStack(item(one.base())))==null,"nation without a profile built a British lorry");
        NationEquipmentProfiles.get(s).set(nation.id(),"united_kingdom",actor,"1936-01-01");
        LocalDate today=HncBridge.historicalDate(s).orElseThrow();
        int open=0,early=0,foreign=0;
        for(var p:plans){
            var c=ContentRegistry.catalog().definitions().get(p.product());
            d.getPlayer().setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(item(p.fitting())));
            var r=d.getRecipe(new ItemStack(item(p.base())));var access=Technology.production(s,nation.id(),p.product());
            if(access.allowed()){open++;check(r!=null&&r.getResultItem(level.registryAccess()).is(HnaItems.all().get(p.product()).get()),"recipe "+p.product());}
            else{check(r==null,"not allowed but made: "+p.product());if(access==Technology.Access.UNLICENSED)foreign++;else early++;}
        }
        log("date {} makeable {} too early {} foreign {}",today,open,early,foreign);
        // the same rule at the end of the period, for each profile
        var end=LocalDate.of(1950,6,1);var sums=new TreeMap<String,Integer>();
        for(String profile:List.of("united_kingdom","canada","australia","india","united_states","germany"))for(var p:plans){
            var c=ContentRegistry.catalog().definitions().get(p.product());
            boolean imported=c.gameplay().getBoolean("imported",false);
            var a=Technology.decide(c,end,false,profile,false);
            if(a.allowed())sums.merge(profile,1,Integer::sum);
            if(imported)check(a.allowed()==profile.equals("united_states"),"import right "+profile+" "+p.product());
            check(Technology.decide(c,end,false,"germany",true)==Technology.Access.LICENSED,"licence "+p.product());
        }
        log("domestic rights by profile {}",sums);
        // one real production cycle: the inputs are used up and a single kit comes out
        {
            var make=plans.stream().filter(p->Technology.production(s,nation.id(),p.product()).allowed()).findFirst().orElseThrow();
            d.getPlayer().setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(item(make.fitting()),2));
            depot.setHeldItem(new ItemStack(item(make.base())));
            for(int i=0;i<120&&f.total()==0;i++){d.setSpeed(32);depot.tick();d.tick();}
            check(f.total()==1,"counter "+f.total());check(d.getPlayer().getMainHandItem().getCount()==1,"fitting not consumed");
            check(depot.getHeldItem().is(HnaItems.all().get(make.product()).get())&&depot.getHeldItem().getCount()==1,"depot "+depot.getHeldItem());
            log("made {} from {} and {}",make.product(),make.base(),make.fitting());
        }
        // the finished vehicle belongs to whoever places it, and strangers cannot use it
        user.setPos(4,-60,30);user.setYRot(90);user.setYHeadRot(90);
        var before=new HashSet<UUID>();for(var v:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class))before.add(v.uniqueUUID);
        var st=new ItemStack(item("mts:hna_gb.gb_bedford_oy"));user.setItemInHand(InteractionHand.MAIN_HAND,st);
        var at=new BlockPos(4,-61,30);
        st.useOn(new UseOnContext(user,InteractionHand.MAIN_HAND,new net.minecraft.world.phys.BlockHitResult(Vec3.atCenterOf(at).add(0,.5,0),Direction.UP,at,false)));
        EntityVehicleF_Physics made=null;for(var v:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class))if(!before.contains(v.uniqueUUID))made=v;
        check(made!=null,"vehicle not placed");
        var entry=VehicleOwnership.get(s).entry(made.uniqueUUID).orElseThrow();
        check(entry.owner().equals(actor)&&entry.kind()==VehicleOwnership.Kind.PRIVATE,"owner "+entry);
        UUID stranger=UUID.randomUUID();
        check(VehicleOwnership.canUse(s,entry,actor)&&!VehicleOwnership.canUse(s,entry,stranger)&&!VehicleOwnership.canManage(s,entry,stranger),"permissions");
        var town2=entry.withOwner(VehicleOwnership.Kind.MUNICIPAL,town);var state=entry.withOwner(VehicleOwnership.Kind.STATE,nation.id());
        check(VehicleOwnership.canUse(s,town2,actor)&&!VehicleOwnership.canUse(s,town2,stranger)&&VehicleOwnership.canUse(s,state,actor)&&!VehicleOwnership.canUse(s,state,stranger),"public ownership");
        log("OWNERSHIP PASS private, municipal and state");
    }
}
