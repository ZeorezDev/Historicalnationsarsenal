package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.client.armor.GeoArmorModels;
import dev.zeorez.historicalnationsarsenal.client.item.*;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.registry.*;
import dev.zeorez.historicalnationsarsenal.registry.clothing.ClothingItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.*;
import dev.zeorez.historicalnationsarsenal.industry.ProductionPlan;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.loadout.*;
import dev.zeorez.historicalnationsarsenal.country.*;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnations.core.WorldRegistry;
import dev.zeorez.historicalnations.api.*;
import dev.zeorez.historicalnations.population.*;
import dev.zeorez.historicalnations.military.MilitaryData;
import net.minecraft.client.*;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.item.*;
import net.minecraft.world.level.GameType;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.*;

@Mod.EventBusSubscriber(modid=MODID)
public class SovietTrial {
    static int frames,ticks;
    static volatile boolean done;
    static volatile int workerId=-1, recruitId=-1;
    static List<ContentDefinition> items(){return ContentRegistry.catalog().sorted().stream().filter(d->d.id().startsWith("su_") && d.category().itemBacked() && !java.util.Set.of("GROUND_VEHICLE","ARMORED_VEHICLE","AIRCRAFT","NAVAL_VEHICLE").contains(d.category().name())).toList();}
    static ItemStack stack(String id){return new ItemStack(HnaItems.all().get(id).get());}
    static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);}
    @SubscribeEvent(priority=net.minecraftforge.eventbus.api.EventPriority.LOWEST) public static void render(RenderGuiEvent.Post event){
        var mc=Minecraft.getInstance();
        if(mc.level==null||mc.player==null||mc.screen!=null||mc.player.tickCount<35)return;
        try{
            var list=items();
            if(frames==0){
                int n=0;
                for(var d:list){
                    check(mc.getResourceManager().getResource(new ResourceLocation(MODID,d.model().texture())).isPresent(),d.id());
                    if(d.behavior().equals("clothing")){
                        check(GeoArmorModels.get(d.model().model())!=null && GeoArmorModels.get(d.model().model(),2)!=null,d.id());
                    }else{
                        var model=GeoItemModels.get(d.model().model());check(model!=null,d.id());
                        for(String label:d.behavior().equals("firearm")?List.of("fire","reload","idle"):List.of("idle")){
                            var clip=BedrockAnimations.get(d.model().animation(),label);
                            check(clip!=null,d.id()+label);clip.apply(model,clip.length()/2);model.reset();
                        }
                    }
                    n++;
                }
                check(n>=98 && n==list.size(),"asset count "+n);
                CreativeModeTabs.tryRebuildTabContents(mc.level.enabledFeatures(),true,mc.level.registryAccess());
                Set<Item> seen=new HashSet<>();
                for(var tab:net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB){
                    var key=net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB.getKey(tab);
                    if(key.getNamespace().equals(MODID)&&key.getPath().startsWith("su_")){
                        for(var s:tab.getDisplayItems())check(seen.add(s.getItem()),"duplicate");
                        LOGGER.info("SU-TAB {} {}",tab.getDisplayName().getString(),tab.getDisplayItems().size());
                    }
                }
                check(seen.containsAll(list.stream().map(d->stack(d.id()).getItem()).toList()),"creative tabs "+seen.size());
                LOGGER.info("SU-CLIENT PASS {} items",n);
            }
            var g=event.getGuiGraphics();
            if (frames<100) {
                g.pose().pushPose();
                g.pose().translate(0,0,700);
            }
            if(frames<30){
                g.fill(0,0,640,360,0xff77828c);
                int i=0;
                for(var d:list){
                    int x=4+i%14*45,y=4+i/14*50;
                    g.pose().pushPose();g.pose().translate(x,y,0);g.pose().scale(2.35f,2.35f,1);g.renderItem(stack(d.id()),0,0);g.pose().popPose();
                    g.pose().pushPose();g.pose().translate(x,y+39,0);g.pose().scale(.51f,.51f,1);g.drawString(mc.font,d.id().substring(3),0,0,0xffffffff);g.pose().popPose();
                    i++;
                }
            }else if(frames<100){
                g.fill(0,0,640,360,0xff84919c);
                var clothes=list.stream().filter(d->d.behavior().equals("clothing")).toList();
                var hands=list.stream().filter(d->!d.behavior().equals("clothing")).toList();
                int page=(frames-30)/10;
                for(int i=0;i<10;i++){
                    int idx=page*10+i;if(idx>=clothes.size())break;
                    var dummy=new ArmorStand(mc.level,0,0,0);dummy.setShowArms(true);
                    var suit=stack(clothes.get(idx).id());
                    dummy.setItemSlot(((ClothingItem)suit.getItem()).getEquipmentSlot(),suit);
                    if(idx<hands.size())dummy.setItemSlot(EquipmentSlot.MAINHAND,stack(hands.get(idx).id()));
                    int x=61+i%5*128,y=154+i/5*175;
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,x,y,66,38,4,dummy);
                    g.drawString(mc.font,clothes.get(idx).id(),x-50,y+4,0xffffffff);
                }
            }
            if(frames<100)g.pose().popPose();
            if(frames==20||frames>=30&&frames<100&&frames%10==6){
                g.flush();Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("SU-RENDER {}",msg.getString()));
            }
            if(frames>=100 && frames<820) {
                var held = list.stream().filter(d->!d.behavior().equals("clothing")).toList();
                String id = held.get((frames-100)/20).id();
                var hand = stack(id);
                mc.player.setItemInHand(InteractionHand.MAIN_HAND,hand);
                mc.player.setXRot(0);
                if(frames%20==17)Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("SU-HAND {} {}",id,msg.getString()));
            }
            if(frames>=820 && frames<855 && done){
                var worker=mc.level.getEntity(workerId);
                var soldier=mc.level.getEntity(recruitId);
                if(worker instanceof Mob a && soldier instanceof Mob b){
                    check(a.getItemBySlot(EquipmentSlot.CHEST).is(stack("su_civil_winter").getItem()),"worker client sync");
                    check(b.getMainHandItem().is(stack("su_mosin30").getItem()),"recruit client sync");
                    g.fill(0,0,640,360,0xff84919c);
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,190,307,129,-55,0,a);
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,440,307,129,70,0,b);
                    if(frames==842){g.flush();Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("SU-NPC PASS {}",msg.getString()));}
                }
            }
            if(++frames>=860&&done)mc.stop();
        }catch(Throwable t){LOGGER.error("SU-FAIL render",t);mc.stop();}
    }
    @SubscribeEvent public static void server(TickEvent.ServerTickEvent e){
        if(e.phase!=TickEvent.Phase.END||e.getServer().getPlayerCount()==0||++ticks!=55)return;
        try{
            var p=e.getServer().getPlayerList().getPlayers().get(0);
            p.setGameMode(GameType.SURVIVAL);p.setXRot(-80);
            int shots=0;
            for(var plan:ProductionPlan.ALL)if(plan.product().startsWith("su_")){
                check(ForgeRegistries.ITEMS.containsKey(new ResourceLocation(plan.base()))&&ForgeRegistries.ITEMS.containsKey(new ResourceLocation(plan.fitting())),plan.toString());
                var s=stack(plan.product());
                if(s.getItem() instanceof FirearmItem gun){
                    p.getInventory().clearContent();p.setItemInHand(InteractionHand.MAIN_HAND,s);
                    p.getInventory().add(new ItemStack(FirearmLogic.ammoItem(gun),gun.magazine()+1));
                    check(FirearmLogic.startReload(p,s,gun),"start "+plan.product());
                    FirearmStack.startReload(s,p.level().getGameTime()-100,10);
                    gun.inventoryTick(s,p.level(),p,0,true);
                    check(FirearmStack.ammo(s)==gun.magazine()&&FirearmLogic.countAmmo(p,gun)==1,"reload "+plan.product());
                    check(FirearmLogic.tryFire(p,InteractionHand.MAIN_HAND,s,gun)&&FirearmStack.ammo(s)==gun.magazine()-1,"shot "+plan.product());
                    check(!FirearmLogic.tryFire(p,InteractionHand.MAIN_HAND,s,gun),"cooldown");shots++;
                }
            }
            check(shots==24,"shots");LOGGER.info("SU-SHOTS PASS {}",shots);
            personnel(p);
            dev.zeorez.historicalnationsarsenal.industry.SovietFactory.run(p.server);
            LOGGER.info("SU-SERVER PASS");
        }catch(Throwable t){LOGGER.error("SU-FAIL server",t);}finally{done=true;}
    }
    @SuppressWarnings("unchecked")
    static void put(WorldRegistry w,String k,UUID id,Object value)throws Exception{
        var f=WorldRegistry.class.getDeclaredField(k);f.setAccessible(true);((Map<UUID,Object>)f.get(w)).put(id,value);
    }
    static void personnel(ServerPlayer p)throws Exception{
        var w=WorldRegistry.get(p.server);var l=p.serverLevel();
        var city=UUID.randomUUID();var nation=UUID.randomUUID();
        put(w,"towns",city,new Town(city,"Test",p.getUUID()));
        put(w,"nations",nation,new Nation(nation,"Trial",city));
        put(w,"playerTowns",p.getUUID(),city);put(w,"townNations",city,nation);
        var profiles=NationEquipmentProfiles.get(p.server);
        LOGGER.info("SU-HNC {} {}",HncBridge.historicalDate(p.server),HncBridge.playerNation(p.server,p.getUUID()));
        for(boolean worker:new boolean[]{true,false}){
            var key=worker?ForgeRegistries.ENTITY_TYPES.getKeys().stream().filter(k->k.getNamespace().equals("workers")&&k.getPath().contains("fisher")).findFirst().orElseThrow():new ResourceLocation("recruits:recruit");
            var mob=(Mob)ForgeRegistries.ENTITY_TYPES.getValue(key).create(l);
            var cid=UUID.randomUUID();
            mob.setPos(p.getX()+1,p.getY(),p.getZ());mob.getPersistentData().putUUID("HncCitizen",cid);
            var row=new CompoundTag();row.putUUID("Id",cid);row.putUUID("Town",city);row.putUUID("Entity",mob.getUUID());
            row.putString("State","LOADED");row.putString("Role",worker?"WORKER":"RECRUIT");row.putString("Name","Trial");
            if(worker){
                mob.getClass().getMethod("setOwnerUUID",Optional.class).invoke(mob,Optional.of(p.getUUID()));
                mob.getClass().getMethod("setIsOwned",boolean.class).invoke(mob,true);
                var job=new CompoundTag();job.putUUID("Id",UUID.randomUUID());job.putUUID("Employer",p.getUUID());job.putUUID("Parcel",UUID.randomUUID());job.putString("Profession",key.toString());row.put("Employment",job);
            }else row.putString("MilitaryClass",key.toString());
            var person=Class.forName(PopulationData.class.getName()+"$Citizen");
            var read=person.getDeclaredMethod("read",CompoundTag.class);read.setAccessible(true);
            var add=PopulationData.class.getDeclaredMethod("add",person);add.setAccessible(true);
            add.invoke(PopulationData.get(p.server),read.invoke(null,row));
            if(!worker){
                var begin=MilitaryData.class.getDeclaredMethod("begin",UUID.class,UUID.class,UUID.class,UUID.class,String.class,String.class);begin.setAccessible(true);
                var rec=(MilitaryData.Soldier)begin.invoke(MilitaryData.get(p.server),cid,mob.getUUID(),city,nation,key.toString(),"Trial");
                rec.status=MilitaryData.Status.ACTIVE;
            }
            mob.setNoAi(true);
            if (worker) workerId=mob.getId(); else recruitId=mob.getId();
            l.addFreshEntity(mob);p.getInventory().clearContent();
            profiles.set(nation,"germany",p.getUUID(),"1936");
            if (worker) {
                p.setItemInHand(InteractionHand.MAIN_HAND,stack("su_fisher"));
                check(!UniformIssue.transfer(p,mob) && !p.getMainHandItem().isEmpty(),"foreign uniform refused");
            } else check(LoadoutService.authorize(p,mob,Loadout.byId("su_sea_crew").orElseThrow()).isPresent(),"foreign kit refused");
            profiles.set(nation,"soviet_union",p.getUUID(),"1936");
            if(worker){
                p.setItemInHand(InteractionHand.MAIN_HAND,stack("su_fisher"));
                check(UniformIssue.transfer(p,mob),"worker");
                check(p.getMainHandItem().isEmpty()&&mob.getItemBySlot(EquipmentSlot.CHEST).is(stack("su_fisher").getItem()),"exchange");
                p.setItemInHand(InteractionHand.MAIN_HAND,stack("su_civil_winter"));
                check(UniformIssue.transfer(p,mob) && p.getInventory().countItem(stack("su_fisher").getItem())==1,"old clothing returned once");
                check(PopulationMilitary.byEntity(p.server,mob.getUUID()).orElseThrow().employed(),"employment");
            }else{
                LOGGER.info("SU-SOLDIER {}",HncBridge.entityNation(mob));
                var kit=Loadout.byId("su_sea_crew").orElseThrow();
                check(!LoadoutService.apply(p,mob,kit).ok(),"empty supply");
                var ship=NavalRegistry.VESSEL.get().create(l);
                ship.setup(HullSpec.all().values().stream().filter(s->!s.category().equals("civilian")).findFirst().orElseThrow(),0);
                for (String name:List.of("su_sea_crew","su_air_crew","su_tank_crew")) {
                    var expected=Loadout.byId(name).orElseThrow();
                    Vehicle vehicle=name.equals("su_sea_crew")?new Sea(ship):(Vehicle)java.lang.reflect.Proxy.newProxyInstance(
                        Vehicle.class.getClassLoader(),new Class<?>[]{Vehicle.class},(obj,m,args)->switch(m.getName()){
                            case "military" -> true;
                            case "aircraft" -> name.equals("su_air_crew");
                            case "roles" -> List.of("operator");
                            default -> throw new AssertionError(m.getName());
                        });
                    p.getInventory().clearContent();
                    UniformIssue.crew(p,vehicle,mob,0);
                    check(expected.slots().keySet().stream().allMatch(s->mob.getItemBySlot(s).isEmpty()),"free crew issue");
                    for(var id:expected.slots().values())p.getInventory().add(stack(id));
                    UniformIssue.crew(p,vehicle,mob,0);
                    check(p.getInventory().isEmpty() && expected.slots().entrySet().stream().allMatch(e->mob.getItemBySlot(e.getKey()).is(stack(e.getValue()).getItem())),name);
                    for(var id:expected.slots().values())p.getInventory().add(stack(id));
                    UniformIssue.crew(p,vehicle,mob,0);
                    check(expected.slots().values().stream().allMatch(id->p.getInventory().countItem(stack(id).getItem())==1),"extra crew issue");
                    p.getInventory().clearContent();
                    for(var s:expected.slots().keySet())mob.setItemSlot(s,ItemStack.EMPTY);
                    LOGGER.info("SU-CREW PASS {}",name);
                }
                for(var id:kit.slots().values())p.getInventory().add(stack(id));
                check(LoadoutService.apply(p,mob,kit).ok() && p.getInventory().isEmpty(),"uniform");
                var line=Loadout.byId("su_line35").orElseThrow();
                for (var id : line.slots().values()) p.getInventory().add(stack(id));
                for (var supply : line.supplies()) p.getInventory().add(new ItemStack(stack(supply.id()).getItem(),supply.count()));
                check(LoadoutService.apply(p,mob,line).ok() && mob.getMainHandItem().is(stack("su_mosin30").getItem())
                        && line.supplies().stream().allMatch(q -> dev.zeorez.historicalnationsarsenal.compat.recruits.RecruitsCompat.stored(mob,stack(q.id()).getItem())==q.count()),"rifle supply");
                check(LoadoutService.authorize(p,mob,Loadout.byId("su_automatic49").orElseThrow()).isPresent(),"late gear");
            }
            check(PopulationMilitary.byEntity(p.server,mob.getUUID()).orElseThrow().id().equals(cid),"identity");
            LOGGER.info("SU-PERSONNEL PASS {}",key);
        }
    }
}
