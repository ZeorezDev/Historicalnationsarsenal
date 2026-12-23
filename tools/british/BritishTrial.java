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
public class BritishTrial {
    static int frames,ticks;
    static volatile boolean done;
    static volatile int workerId=-1, recruitId=-1;
    static List<ContentDefinition> items(){return ContentRegistry.catalog().sorted().stream().filter(d->d.id().startsWith("gb_") && d.category().itemBacked() && !java.util.Set.of("GROUND_VEHICLE","ARMORED_VEHICLE","AIRCRAFT","NAVAL_VEHICLE").contains(d.category().name())).toList();}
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
                check(n==146 && n==list.size(),"asset count "+n);
                CreativeModeTabs.tryRebuildTabContents(mc.level.enabledFeatures(),true,mc.level.registryAccess());
                Set<Item> seen=new HashSet<>();
                for(var tab:net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB){
                    var key=net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB.getKey(tab);
                    if(key.getNamespace().equals(MODID)&&key.getPath().startsWith("gb_")){
                        for(var s:tab.getDisplayItems()){
                            check(seen.add(s.getItem()),"duplicate");
                            var def=((HistoricalItem)s.getItem()).definition();
                            check(key.getPath().equals("gb_"+def.gameplay().getString("british_tab","")),def.id()+" tab");
                            check(!s.getHoverName().getString().startsWith("item."),def.id()+" name");
                        }
                        LOGGER.info("GB-TAB {} {}",tab.getDisplayName().getString(),tab.getDisplayItems().size());
                    }
                }
                check(seen.containsAll(list.stream().map(d->stack(d.id()).getItem()).toList()),"creative tabs "+seen.size());
                LOGGER.info("GB-CLIENT PASS {} items",n);
            }
            var g=event.getGuiGraphics();
            if (frames<130) {
                g.pose().pushPose();
                g.pose().translate(0,0,700);
            }
            if(frames<30){
                g.fill(0,0,640,360,0xff77828c);
                int i=0;
                for(var d:list){
                    int x=4+i%17*37,y=3+i/17*39;
                    g.pose().pushPose();g.pose().translate(x,y,0);g.pose().scale(1.84f,1.84f,1);g.renderItem(stack(d.id()),0,0);g.pose().popPose();
                    g.pose().pushPose();g.pose().translate(x,y+31,0);g.pose().scale(.39f,.39f,1);g.drawString(mc.font,d.id().substring(3),0,0,0xffffffff);g.pose().popPose();
                    i++;
                }
            }else if(frames<130){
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
            if(frames<130)g.pose().popPose();
            if(frames==20||frames>=30&&frames<130&&frames%10==6){
                g.flush();Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("GB-RENDER {}",msg.getString()));
            }
            if(frames>=130 && frames<1050) {
                var held = list.stream().filter(d->!d.behavior().equals("clothing")).toList();
                String id = held.get((frames-130)/20).id();
                var hand = stack(id);
                mc.player.setItemInHand(InteractionHand.MAIN_HAND,hand);
                mc.player.setXRot(0);
                if (id.equals("gb_bren1") || id.equals("gb_no4t") || id.equals("gb_sten2") || id.equals("gb_smle") || id.equals("gb_webley6")){
                    int step=(frames-130)%20;
                    if(step>=5&&step<9) FirearmStack.setLastShot(hand,mc.level.getGameTime()-(step-5));
                    else if (step>=9&&step<15) FirearmStack.startReload(hand,mc.level.getGameTime()-3*(step-9),20);
                    Screenshot.grab(mc.gameDirectory, String.format(java.util.Locale.ROOT,"clip_%s_%02d.png",id,step),mc.getMainRenderTarget(),msg->{});
                }
                if((frames-130)%20==17)Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("GB-HAND {} {}",id,msg.getString()));
            }
            if(frames>=1050 && frames<1085 && done){
                var worker=mc.level.getEntity(workerId);
                var soldier=mc.level.getEntity(recruitId);
                if(worker instanceof Mob a && soldier instanceof Mob b){
                    check(a.getItemBySlot(EquipmentSlot.CHEST).is(stack("gb_civil_winter").getItem()),"worker client sync");
                    check(b.getMainHandItem().is(stack("gb_smle").getItem()),"recruit client sync");
                    g.pose().pushPose();g.pose().translate(0,0,700);
                    g.fill(0,0,640,360,0xff84919c);
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,190,307,129,(frames-1067)*6,0,a);
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,440,307,129,(1067-frames)*6,0,b);
                    g.pose().popPose();
                    if(frames>=1052 && frames<=1081){
                        g.flush();Screenshot.grab(mc.gameDirectory,"personnel_"+frames+".png",mc.getMainRenderTarget(),msg->{});
                    }
                    if(frames==1072){g.flush();Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("GB-NPC PASS {}",msg.getString()));}
                }
            }
            if(frames>=1090 && frames<1270 && done) {
                if(frames==1100)LOGGER.info("GB-CAPTURE range");
                boolean aim=frames>=1130 && frames<1195;
                mc.options.keyShift.setDown(aim);
                mc.player.setXRot(0);
                mc.player.setItemInHand(InteractionHand.MAIN_HAND,stack(frames<1195?"gb_no4":"gb_sten5"));
                if(frames>=1100) Screenshot.grab(mc.gameDirectory,"range_"+frames+".png",mc.getMainRenderTarget(),msg->{});
            }
            if (frames>=1270 && frames<1520 && done) {
                mc.player.setXRot(-5);
                int phase=frames-1270;
                if(phase==15 || phase==249)LOGGER.info("GB-CAPTURE live {}",phase);
                if(phase==0 || phase==45 || phase==82 || phase==113 || phase==235) {
                    var server=mc.getSingleplayerServer();
                    server.execute(()->{
                        try {
                            var p=server.getPlayerList().getPlayers().get(0);
                            if(phase==0){
                                p.getInventory().clearContent();
                                var s=stack("gb_smle");
                                FirearmStack.setAmmo(s,2);
                                p.setItemInHand(InteractionHand.MAIN_HAND,s);
                                var gun=(FirearmItem)s.getItem();
                                p.getInventory().add(new ItemStack(FirearmLogic.ammoItem(gun),gun.magazine()));
                            }else{
                                var s=p.getMainHandItem();
                                var gun=(FirearmItem)s.getItem();
                                if(phase==113)check(FirearmLogic.startReload(p,s,gun),"live reload");
                                else if(phase==235){
                                    check(FirearmStack.ammo(s)==gun.magazine() && FirearmLogic.countAmmo(p,gun)==0,"live consumption");
                                    LOGGER.info("GB-LIVE PASS");
                                }else check(FirearmLogic.tryFire(p,InteractionHand.MAIN_HAND,s,gun),"live fire");
                            }
                        } catch(Throwable t){LOGGER.error("GB-FAIL live",t);}
                    });
                }
                if(phase>=15)Screenshot.grab(mc.gameDirectory,"live_"+frames+".png",mc.getMainRenderTarget(),msg->{});
            }
            if(frames>=1520 && frames%5==1){
                var kits=Loadout.all().stream().filter(k->k.id().startsWith("gb_")).sorted(Comparator.comparing(Loadout::id)).toList();
                check(kits.size()==33,"kits");
                int page=(frames-1520)/5;
                g.pose().pushPose();g.pose().translate(0,0,700);
                g.fill(0,0,640,360,0xff415464);
                g.fill(0,0,640,40,0xff202f3a);
                g.drawString(mc.font,"HNA   /   0.13.0      BRITISH & COMMONWEALTH     •     "+(page+1)+" / 6",24,16,0xfff6e2ae);
                var saved=new EnumMap<EquipmentSlot,ItemStack>(EquipmentSlot.class);
                for(var slot:EquipmentSlot.values())saved.put(slot,mc.player.getItemBySlot(slot));
                for(int n=0;n<6 && page*6+n<kits.size();n++){
                    var kit=kits.get(page*6+n);
                    for(var slot:EquipmentSlot.values())mc.player.setItemSlot(slot,kit.slots().containsKey(slot)?stack(kit.slots().get(slot)):ItemStack.EMPTY);
                    int x=57+105*n;
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,x,292,91,34,2,mc.player);
                    g.drawCenteredString(mc.font,kit.id().substring(3),x,314,0xffffffff);
                }
                saved.forEach(mc.player::setItemSlot);
                g.pose().popPose();g.flush();
                Screenshot.grab(mc.gameDirectory,"kit_"+page+".png",mc.getMainRenderTarget(),msg->{});
            }
            if(++frames>=1550&&done)mc.stop();
        }catch(Throwable t){LOGGER.error("GB-FAIL render",t);mc.stop();}
    }
    @SubscribeEvent public static void server(TickEvent.ServerTickEvent e){
        if(e.phase!=TickEvent.Phase.END||e.getServer().getPlayerCount()==0||++ticks!=55)return;
        try{
            var p=e.getServer().getPlayerList().getPlayers().get(0);
            p.setGameMode(GameType.SURVIVAL);p.setXRot(-80);
            int shots=0, thrown=0;
            for(var plan:ProductionPlan.ALL)if(plan.product().startsWith("gb_")){
                check(ForgeRegistries.ITEMS.containsKey(new ResourceLocation(plan.base()))&&ForgeRegistries.ITEMS.containsKey(new ResourceLocation(plan.fitting())),plan.toString());
            }
            for (var entry:items()) {
                var s=stack(entry.id());
                if (s.getItem() instanceof ClothingItem suit) {
                    var slot=suit.getEquipmentSlot();
                    p.setItemSlot(slot,s);
                    check(p.getItemBySlot(slot)==s,entry.id()+" equip");
                    p.setItemSlot(slot,ItemStack.EMPTY);
                }
                if(s.getItem() instanceof FirearmItem gun){
                    check(HnaSounds.get(gun.values().getString("sound","")).isPresent(),entry.id()+" audio");
                    if (!gun.usesMagazine()){
                        s.setCount(2);p.setItemInHand(InteractionHand.MAIN_HAND,s);
                        gun.use(p.level(),p,InteractionHand.MAIN_HAND);
                        gun.use(p.level(),p,InteractionHand.MAIN_HAND);
                        check(s.getCount()==1 && p.getCooldowns().isOnCooldown(gun),entry.id()+" grenade");
                        thrown++;continue;
                    }
                    p.getInventory().clearContent();p.setItemInHand(InteractionHand.MAIN_HAND,s);
                    p.getInventory().add(new ItemStack(FirearmLogic.ammoItem(gun),gun.magazine()+1));
                    check(FirearmLogic.startReload(p,s,gun),"start "+entry.id());
                    FirearmStack.startReload(s,p.level().getGameTime()-100,10);
                    gun.inventoryTick(s,p.level(),p,0,true);
                    check(FirearmStack.ammo(s)==gun.magazine()&&FirearmLogic.countAmmo(p,gun)==1,"reload "+entry.id());
                    check(FirearmLogic.tryFire(p,InteractionHand.MAIN_HAND,s,gun)&&FirearmStack.ammo(s)==gun.magazine()-1,"shot "+entry.id());
                    check(!FirearmLogic.tryFire(p,InteractionHand.MAIN_HAND,s,gun),"cooldown");shots++;
                }
            }
            check(shots==31 && thrown==2,"shots");LOGGER.info("GB-SHOTS PASS {}",shots);
            personnel(p);
            for(var entry:items()) {
                var s=stack(entry.id());
                if(!entry.behavior().equals("equipment"))continue;
                p.setItemInHand(InteractionHand.MAIN_HAND,s);
                switch(entry.gameplay().getString("function","")){
                    case "bayonet" -> check(s.getItem() instanceof SwordItem,"melee");
                    case "shovel" -> check(s.getItem() instanceof ShovelItem,"shovel");
                    case "ammunition" -> check(s.getMaxStackSize()==64,"ammo");
                    case "storage" -> {
                        s.use(p.level(),p,InteractionHand.MAIN_HAND);
                        check(p.containerMenu!=p.inventoryMenu,"container");
                        p.closeContainer();
                    }
                    case "medical_kit" -> {
                        p.setHealth(9);
                        s.finishUsingItem(p.level(),p);
                        check(p.getHealth()>9 && s.getDamageValue()==1,"dressings");
                    }
                    case "canteen" -> {
                        s.finishUsingItem(p.level(),p);check(s.getDamageValue()==1,"canteen");
                    }
                    case "binoculars" -> {
                        s.use(p.level(),p,InteractionHand.MAIN_HAND);check(p.isUsingItem(),"optics");p.stopUsingItem();
                    }
                    case "field_telephone" -> {
                        s.use(p.level(),p,InteractionHand.MAIN_HAND);check(p.getCooldowns().isOnCooldown(s.getItem()),"radio");
                    }
                    default -> throw new AssertionError(entry.id());
                }
                LOGGER.info("GB-GEAR PASS {}",entry.id());
            }
            p.getInventory().clearContent();
            dev.zeorez.historicalnationsarsenal.industry.BritishFactory.run(p.server);
            LOGGER.info("GB-SERVER PASS");
        }catch(Throwable t){LOGGER.error("GB-FAIL server",t);}finally{done=true;}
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
        LOGGER.info("GB-HNC {} {}",HncBridge.historicalDate(p.server),HncBridge.playerNation(p.server,p.getUUID()));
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
                p.setItemInHand(InteractionHand.MAIN_HAND,stack("gb_fisher"));
                check(!UniformIssue.transfer(p,mob) && !p.getMainHandItem().isEmpty(),"foreign uniform refused");
            } else check(LoadoutService.authorize(p,mob,Loadout.byId("gb_sea_crew").orElseThrow()).isPresent(),"foreign kit refused");
            profiles.set(nation,"united_kingdom",p.getUUID(),"1936");
            if(worker){
                int transfers=0;
                for(var d:items())if(d.gameplay().getString("british_tab","").equals("civilian")){
                    p.getInventory().clearContent();
                    var piece=stack(d.id());
                    var item=(ClothingItem)piece.getItem();
                    var slot=item.getEquipmentSlot();
                    var old=mob.getItemBySlot(slot).copy();
                    p.setItemInHand(InteractionHand.MAIN_HAND,piece);
                    boolean ready=d.availability().availableOn(HistoricalDates.today(p.server));
                    check(UniformIssue.transfer(p,mob)==ready,d.id()+" employment");
                    if(ready){
                        check(mob.getItemBySlot(slot).is(item) && p.getInventory().countItem(item)==0,d.id()+" issued once");
                        if(!old.isEmpty()) check(p.getInventory().countItem(old.getItem())==1,d.id()+" old returned");
                        transfers++;
                    } else check(p.getMainHandItem().is(item) && ItemStack.matches(old,mob.getItemBySlot(slot)),d.id()+" unchanged");
                }
                LOGGER.info("GB-WORKER valid exchanges {}",transfers);
                p.getInventory().clearContent();
                for(var slot: List.of(EquipmentSlot.HEAD,EquipmentSlot.CHEST,EquipmentSlot.LEGS,EquipmentSlot.FEET))mob.setItemSlot(slot,ItemStack.EMPTY);
                p.setItemInHand(InteractionHand.MAIN_HAND,stack("gb_fisher"));
                check(UniformIssue.transfer(p,mob),"worker");
                check(p.getMainHandItem().isEmpty()&&mob.getItemBySlot(EquipmentSlot.CHEST).is(stack("gb_fisher").getItem()),"exchange");
                p.setItemInHand(InteractionHand.MAIN_HAND,stack("gb_civil_winter"));
                check(UniformIssue.transfer(p,mob) && p.getInventory().countItem(stack("gb_fisher").getItem())==1,"old clothing returned once");
                check(PopulationMilitary.byEntity(p.server,mob.getUUID()).orElseThrow().employed(),"employment");
            }else{
                for (String country:Commonwealth.PROFILES) {
                    profiles.set(nation,country,p.getUUID(),"1936");
                    check(LoadoutService.authorize(p,mob,Loadout.byId("gb_line36").orElseThrow()).isEmpty(),country+" shared kit");
                    check(LoadoutService.authorize(p,mob,Loadout.byId("gb_australian").orElseThrow()).isEmpty()==country.equals("australia"),country+" regional kit");
                }
                profiles.set(nation,"united_kingdom",p.getUUID(),"1936");
                LOGGER.info("GB-PROFILES PASS {}",Commonwealth.PROFILES.size());
                LOGGER.info("GB-SOLDIER {}",HncBridge.entityNation(mob));
                var kit=Loadout.byId("gb_sea_crew").orElseThrow();
                check(!LoadoutService.apply(p,mob,kit).ok(),"empty supply");
                var ship=NavalRegistry.VESSEL.get().create(l);
                ship.setup(HullSpec.all().values().stream().filter(s->!s.category().equals("civilian")).findFirst().orElseThrow(),0);
                for (String name:List.of("gb_sea_crew","gb_air_crew","gb_tank_crew")) {
                    var expected=Loadout.byId(name).orElseThrow();
                    Vehicle vehicle=name.equals("gb_sea_crew")?new Sea(ship):(Vehicle)java.lang.reflect.Proxy.newProxyInstance(
                        Vehicle.class.getClassLoader(),new Class<?>[]{Vehicle.class},(obj,m,args)->switch(m.getName()){
                            case "military" -> true;
                            case "aircraft" -> name.equals("gb_air_crew");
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
                    LOGGER.info("GB-CREW PASS {}",name);
                }
                for(var id:kit.slots().values())p.getInventory().add(stack(id));
                check(LoadoutService.apply(p,mob,kit).ok() && p.getInventory().isEmpty(),"uniform");
                var line=Loadout.byId("gb_line36").orElseThrow();
                for (var id : line.slots().values()) p.getInventory().add(stack(id));
                for (var supply : line.supplies()) p.getInventory().add(new ItemStack(stack(supply.id()).getItem(),supply.count()));
                check(LoadoutService.apply(p,mob,line).ok() && mob.getMainHandItem().is(stack("gb_smle").getItem())
                        && line.supplies().stream().allMatch(q -> dev.zeorez.historicalnationsarsenal.compat.recruits.RecruitsCompat.stored(mob,stack(q.id()).getItem())==q.count()),"rifle supply");
                check(LoadoutService.authorize(p,mob,Loadout.byId("gb_line49").orElseThrow()).isPresent(),"late gear");
            }
            check(PopulationMilitary.byEntity(p.server,mob.getUUID()).orElseThrow().id().equals(cid),"identity");
            LOGGER.info("GB-PERSONNEL PASS {}",key);
        }
    }
}
