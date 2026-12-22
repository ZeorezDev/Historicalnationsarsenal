package dev.zeorez.historicalnationsarsenal.navaltest;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnations.integration.TownTerritories;
import dev.zeorez.historicalnations.population.*;
import dev.zeorez.historicalnations.property.PropertyBook;
import dev.zeorez.historicalnationsarsenal.crew.*;
import dev.zeorez.historicalnationsarsenal.naval.*;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.Container;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.navaltest.NavalTest.*;

/** Disposable integrated world only. Seed two workers and employment records, then use the production dispatcher. */
final class CrewTrial {
    static final BlockPos dock=new BlockPos(3,60,0);
    static Fleet.Trip trip;
    static boolean panel,uiShot,awayShot;
    static boolean storageBlocked;
    static boolean deployed,away,finished,shot,boarded;
    static int start;
    static int frames;
    static float fuelBefore;

    static void server(ServerPlayer p,ServerLevel l){
        if(finished||t<30)return;
        if(Boolean.getBoolean("hna.publicTrial")){
            try{PublicServiceTrial.server(p,l,t);}catch(Throwable ex){ex.printStackTrace();finished=true;}
            return;
        }
        if(Boolean.getBoolean("hna.fishingFleet")){
            try{FishingFleetTrial.server(p,l);}catch(Throwable ex){ex.printStackTrace();check(false,"exception "+ex);FishingFleetTrial.finished=true;}
            return;
        }
        if(Boolean.getBoolean("hna.crewTransport")){
            try{TransportTrial.server(p,l);}catch(Throwable ex){ex.printStackTrace();finished=true;}
            return;
        }
        try{
            if(t==30){
                p.setGameMode(net.minecraft.world.level.GameType.CREATIVE);
                p.getAbilities().flying=true;p.onUpdateAbilities();
                p.connection.teleport(16,66,-12,135,15);
                l.setDayTime(2000);
                for(int x=-15;x<=15;x++)for(int z=-16;z<=52;z++)for(int y=50;y<60;y++)
                    l.setBlock(new BlockPos(x,y,z),(y==50||Math.abs(x)==15||z==-16||z==52?Blocks.STONE:Blocks.WATER).defaultBlockState(),18);
            }
            if(Boolean.getBoolean("hna.recruitTrial")){
                finished=RecruitTrial.run(p,l,t);
                return;
            }
            if(t==30){
                for(int z=-6;z<7;z++)l.setBlock(new BlockPos(3,60,z),Blocks.OAK_PLANKS.defaultBlockState(),3);
                // Boarding course: a stone quay east of the dock, split by a wall whose only gap is a closed oak door.
                for(int x=4;x<=24;x++)for(int z=-8;z<=8;z++){
                    l.setBlock(new BlockPos(x,60,z),Blocks.STONE.defaultBlockState(),3);
                    for(int y=61;y<=64;y++)l.setBlock(new BlockPos(x,y,z),Blocks.AIR.defaultBlockState(),3);
                }
                for(int z=-8;z<=8;z++)for(int y=61;y<=63;y++)if(z!=3||y==63)l.setBlock(new BlockPos(10,y,z),Blocks.STONE_BRICKS.defaultBlockState(),3);
                for(int x=4;x<=24;x++)for(int z:new int[]{-9,9})for(int y=60;y<=62;y++)l.setBlock(new BlockPos(x,y,z),Blocks.STONE_BRICKS.defaultBlockState(),3);
                var door=Blocks.OAK_DOOR.defaultBlockState().setValue(net.minecraft.world.level.block.DoorBlock.FACING,net.minecraft.core.Direction.EAST);
                l.setBlock(new BlockPos(10,61,3),door.setValue(net.minecraft.world.level.block.DoorBlock.HALF,net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER),3);
                l.setBlock(new BlockPos(10,62,3),door.setValue(net.minecraft.world.level.block.DoorBlock.HALF,net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER),3);
                l.setBlock(dock,Blocks.BARREL.defaultBlockState(),3);
                var food=net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ITEM,
                    ResourceLocation.parse("historical_nations:municipal_food"));

                check(new ItemStack(Items.COD).is(food)
                    &&new ItemStack(Items.COOKED_SALMON).is(food)
                    &&new ItemStack(Items.TROPICAL_FISH).is(food)
                    &&!new ItemStack(Items.PUFFERFISH).is(food),"HNC food tag and puffer exclusion");
                Container full=(Container)l.getBlockEntity(dock);
                for(int i=0;i<full.getContainerSize();i++)full.setItem(i,new ItemStack(Items.STONE,64));
                vessel=NavalRegistry.VESSEL.get().create(l);vessel.setup(HullSpec.get(NavalTest.hull("de_trawler")),0);
                vessel.setPos(.5,59.89,.5);l.addFreshEntity(vessel);
                VehicleOwnership.get(p.server).registerPlaced(vessel.getUUID(),p.getUUID(),"naval:de_trawler",l.getGameTime());
                var data=Fleet.get(p.server);
                trip=new Fleet.Trip();trip.actor=p.getUUID();trip.body=trip.vehicle=vessel.getUUID();
                trip.name="Nordsee 11";trip.dim=l.dimension().location().toString();
                trip.stops.add(new Fleet.Stop(new BlockPos(0,60,0),dock,Fleet.Policy.PORT));
                trip.stops.add(new Fleet.Stop(new BlockPos(0,60,33),null,Fleet.Policy.GROUND));
                data.trips.put(trip.vehicle,trip);
                // Start behind the wall: the only walkable way to the dock is through the closed door.
                for(int i=0;i<2;i++)seed(p,l,data,i,new net.minecraft.world.phys.Vec3(20.5,61,-5.5+i*2));
                var copy=Fleet.load(data.save(new CompoundTag()));
                check(copy.trips.get(trip.vehicle).crew.size()==2&&!copy.assign(new Fleet.Trip(),trip.crew.get(0)),"crew roundtrip and duty uniqueness");
                mapMarks(p,l,data);
                trip.mode=Fleet.Mode.BOARD;data.setDirty();
            }
            if(t>=75&&!boarded){
                if(t%20==0)for(var m:trip.crew.values())if(l.getEntity(m.entity()) instanceof Mob w)
                    log("BOARD {} seat {} at {} passenger {} door open {}",t,m.seat(),w.position(),w.isPassenger(),
                        l.getBlockState(new BlockPos(10,61,3)).getValue(net.minecraft.world.level.block.DoorBlock.OPEN));
                if(vessel.getPassengers().size()==2&&trip.mode!=Fleet.Mode.BOARD){
                    boarded=true;
                    check(trip.mode==Fleet.Mode.IDLE,"Workers walked through the door and boarded without assistance",t-30,"ticks",trip.mode,trip.warning);
                    check(!l.getBlockState(new BlockPos(10,61,3)).getValue(net.minecraft.world.level.block.DoorBlock.OPEN),"door closed behind boarding crew");
                    trip.mode=Fleet.Mode.ROUTE;trip.leg=0;
                }else if(t>75+1500||trip.mode==Fleet.Mode.PAUSED){
                    check(false,"Worker boarding",trip.mode,trip.warning,vessel.getPassengers().size());
                    finished=true;return;
                }else return;
                start=t;fuelBefore=vessel.fuel();
            }
            if(t%40==0)log("CREW {} {} {} position {} speed {} fuel {} net {} catch {} mspt {}",t,trip.mode,trip.warning,vessel.position(),vessel.speed(),vessel.fuel(),vessel.net(),Arrays.toString(trip.caught),p.server.getAverageTickTime());
            if(vessel.getZ()>28)away=true;
            if(vessel.net()>.8)deployed=true;
            if(trip.mode==Fleet.Mode.PAUSED&&trip.warning.equals("full")&&!storageBlocked){
                storageBlocked=true;
                int total=0;
                for(int i=0;i<vessel.cargo().getContainerSize();i++)total+=vessel.cargo().getItem(i).getCount();
                check(total>0&&total==Arrays.stream(trip.caught).sum()&&trip.runs==0,"full depot retained entire catch",total);
                ((Container)l.getBlockEntity(dock)).clearContent();
                trip.mode=trip.resume;
            }
            if(trip.runs>0||t>start+1600||trip.mode==Fleet.Mode.PAUSED&&t>start+35){
                check(storageBlocked,"warehouse back pressure tested");
                check(away&&deployed,"trawler moved to ground and deployed net");
                var barrel=(Container)l.getBlockEntity(dock);
                int count=0;
                for(int i=0;i<barrel.getContainerSize();i++)if(Fishery.species(barrel.getItem(i))>=0)count+=barrel.getItem(i).getCount();
                check(count>0&&count==Arrays.stream(trip.caught).sum()&&vessel.cargo().isEmpty()&&trip.runs==1,"actual return and warehouse conservation",count,trip.runs,trip.warning);
                check(vessel.getZ()<4&&vessel.fuel()<Math.min(12000,vessel.spec().fuelCapacity()*.5)||vessel.fuel()<fuelBefore,"physical return and fuel consumption",vessel.position(),vessel.fuel());

                // Verify fishing pressure reduction & gradual full recovery
                var data=Fleet.get(p.server);
                var prodMethod=Fishery.class.getDeclaredMethod("productivityAt",Fleet.class,String.class,BlockPos.class,long.class);
                prodMethod.setAccessible(true);
                String dim=l.dimension().location().toString();
                BlockPos groundPos=new BlockPos(0,60,33);
                double reduced=(double)prodMethod.invoke(null,data,dim,groundPos,l.getGameTime());
                double recovered=(double)prodMethod.invoke(null,data,dim,groundPos,l.getGameTime()+30000L);
                check(reduced<1.0&&recovered>=0.999,"fishing pressure and gradual recovery",reduced,recovered);

                // Verify HNC PopulationService municipal food depot counts & consumes landed fish while excluding pufferfish
                verifyMunicipalFoodConsumption(p,l,barrel,count);

                // Verify vessel destruction releases crew duty without duplicating citizens
                verifyDestructionCleanup(p,l,data);

                log("CREW FINISHED {} failures heap {} MB",fails,(Runtime.getRuntime().totalMemory()-Runtime.getRuntime().freeMemory())/1048576);
                finished=true;
            }
        }catch(Throwable ex){ex.printStackTrace();finished=true;}
    }

    /** HNC map right-click path: far, shallow, too-near and valid fishing grounds, then restore the route. */
    static void mapMarks(ServerPlayer p,ServerLevel l,Fleet data)throws Exception{
        var mark=Console.class.getDeclaredMethod("mapMark",ServerPlayer.class,Fleet.class,Console.Input.class,CompoundTag.class,String.class);
        mark.setAccessible(true);
        String dim=l.dimension().location().toString();
        java.util.function.BiFunction<Fleet.Policy,String,String> at=(pol,xz)->{
            try{return (String)mark.invoke(null,p,data,new Console.Input("mapmark",trip.vehicle,pol.ordinal(),xz),new CompoundTag(),dim);}
            catch(Exception ex){throw new RuntimeException(ex);}
        };
        var G=Fleet.Policy.GROUND;var W=Fleet.Policy.PASS;
        var savedGround=trip.stops.remove(trip.stops.size()-1);
        int before=trip.stops.size();
        String far=at.apply(G,"4000,4000");
        var farStop=trip.stops.get(trip.stops.size()-1);
        check(far.isEmpty()&&trip.stops.size()==before+1&&farStop.pos().getY()==l.getSeaLevel()-1,"map fishing ground on unloaded far water",far,farStop.pos());
        trip.stops.remove(trip.stops.size()-1);
        check(at.apply(G,"20,0").equals("ground_shallow"),"map rejects fishing ground on land");
        check(at.apply(G,"0,10").equals("ground_near"),"map rejects fishing ground near port");
        String ok=at.apply(G,"0,40");
        check(ok.isEmpty()&&trip.stops.size()==before+1,"map adds loaded deep fishing ground",ok);
        String again=at.apply(G,"0,40"),other=at.apply(G,"0,30"),after=at.apply(W,"0,25");
        check(again.equals("ground_exists")&&other.equals("ground_exists")&&after.equals("ground_last")&&trip.stops.size()==before+1,
            "map allows one fishing ground per route, as the last stop",again,other,after);
        trip.stops.remove(trip.stops.size()-1);
        String first=at.apply(W,"0,20"),stacked=at.apply(W,"1,21");
        check(first.isEmpty()&&stacked.equals("stop_duplicate")&&trip.stops.size()==before+1,"map rejects a stop stacked on the previous one",first,stacked);
        trip.stops.remove(trip.stops.size()-1);
        trip.stops.add(savedGround);
    }
    static void verifyMunicipalFoodConsumption(ServerPlayer p,ServerLevel l,Container barrel,int landedEdible)throws Exception{
        // Put 1 poisonous pufferfish in the last slot alongside the landed cod/salmon
        barrel.setItem(26,new ItemStack(Items.PUFFERFISH,1));
        var s=p.server;
        var w=WorldRegistry.get(s);
        // The captain governs this port; a stranger's town would rightly refuse the restarted route.
        UUID mayorId=p.getUUID(),townId=UUID.randomUUID();
        var mayor=new FakePlayer(l,new GameProfile(mayorId,"PortMayor"));
        mayor.setPos(dock.getX(),dock.getY(),dock.getZ());
        var loc=new Territory.Location(l.dimension().location(),dock.getX()>>4,dock.getZ()>>4);
        var claim=TownTerritories.class.getDeclaredMethod("claimInOpac",ServerPlayer.class,UUID.class,Territory.Location.class);
        claim.setAccessible(true);
        int idx=(int)claim.invoke(new TownTerritories(s),mayor,townId,loc);
        var ctor=Geography.Founding.class.getDeclaredConstructor(int.class,String.class);
        ctor.setAccessible(true);
        int num=w.nations().size()+11;
        w.createTownWithTerritory(townId,mayorId,ctor.newInstance(num,"Cuxhaven"+num),loc,new Territory(townId,mayorId,idx));
        var parcel=PropertyBook.effectiveParcel(s,loc.dimension(),dock).orElseThrow();

        var pop=PopulationData.get(s);
        var sitesField=PopulationData.class.getDeclaredField("sites");sitesField.setAccessible(true);
        var debtField=PopulationData.class.getDeclaredField("foodDebt");debtField.setAccessible(true);
        var useClass=Class.forName(PopulationData.class.getName()+"$Use");
        Object foodUse=Arrays.stream(useClass.getEnumConstants()).filter(e->e.toString().equals("FOOD")).findFirst().orElseThrow();
        var desigCtor=Class.forName(PopulationData.class.getName()+"$Designation")
            .getDeclaredConstructor(UUID.class,UUID.class,UUID.class,useClass);
        desigCtor.setAccessible(true);
        var site=new PopulationData.Site(l.dimension().location().toString(),dock.asLong());
        @SuppressWarnings("unchecked") var sitesMap=(Map<Object,Object>)sitesField.get(pop);
        sitesMap.put(site,desigCtor.newInstance(townId,parcel.id(),mayorId,foodUse));
        @SuppressWarnings("unchecked") var debtMap=(Map<UUID,Double>)debtField.get(pop);
        debtMap.put(townId,1.0);

        var foodMethod=PopulationService.class.getDeclaredMethod("food",net.minecraft.server.MinecraftServer.class,PopulationData.class,UUID.class,boolean.class);
        foodMethod.setAccessible(true);
        // HNC measures depot stock in nutrition points (vanilla food values), not item counts.
        long nutrition=0;int itemsBefore=0;
        for(int i=0;i<26;i++){
            ItemStack st=barrel.getItem(i);var props=st.getFoodProperties(null);
            if(Fishery.species(st)>=0){itemsBefore+=st.getCount();if(props!=null)nutrition+=(long)props.getNutrition()*st.getCount();}
        }
        long availableBefore=(long)foodMethod.invoke(null,s,pop,townId,false);
        long availableAfter=(long)foodMethod.invoke(null,s,pop,townId,true);
        int itemsAfter=0;
        for(int i=0;i<26;i++)if(Fishery.species(barrel.getItem(i))>=0)itemsAfter+=barrel.getItem(i).getCount();
        boolean pufferIntact=barrel.getItem(26).is(Items.PUFFERFISH)&&barrel.getItem(26).getCount()==1;
        // Remove the test pufferfish so dedicated restart scripts continue to inspect pure landed catch (3 fish)
        barrel.setItem(26,ItemStack.EMPTY);
        // Restore the 1 consumed edible fish so crew_restart.py sees all 3 landed fish on disk!
        for(int i=0;i<barrel.getContainerSize();i++){
            ItemStack st=barrel.getItem(i);
            if(!st.isEmpty()&&Fishery.species(st)>=0){st.grow(1);break;}
        }
        check(itemsBefore==landedEdible&&availableBefore==nutrition&&itemsAfter==landedEdible-1&&availableAfter<availableBefore&&pufferIntact,
            "HNC municipal food depot consumed landed fish and ignored pufferfish",itemsBefore,itemsAfter,nutrition,availableBefore,availableAfter,pufferIntact);
    }

    static void verifyDestructionCleanup(ServerPlayer p,ServerLevel l,Fleet data)throws Exception{
        var aux=NavalRegistry.VESSEL.get().create(l);aux.setup(HullSpec.get(NavalTest.hull("de_harbour_tug")),0);
        aux.setPos(-8.5,59.89,.5);l.addFreshEntity(aux);
        VehicleOwnership.get(p.server).registerPlaced(aux.getUUID(),p.getUUID(),"naval:de_harbour_tug",l.getGameTime());
        var auxTrip=new Fleet.Trip();auxTrip.actor=p.getUUID();auxTrip.body=auxTrip.vehicle=aux.getUUID();
        auxTrip.name="Aux Tug";auxTrip.dim=l.dimension().location().toString();
        data.trips.put(aux.getUUID(),auxTrip);
        UUID cid=UUID.randomUUID(),eid=UUID.randomUUID();
        check(data.assign(auxTrip,new Fleet.Member(cid,eid,"Temp Sailor",0))&&data.assigned(cid),"temp crew assigned");
        VehicleOwnership.get(p.server).remove(aux.getUUID());
        aux.discard();
        // Trigger cleanup check by freeing via remove
        data.remove(auxTrip);
        check(!data.assigned(cid)&&!data.trips.containsKey(aux.getUUID()),"vessel destruction releases crew duty");
    }

    static void seed(ServerPlayer p,ServerLevel l,Fleet data,int seat)throws Exception{
        var vehicle=l.getEntity(trip.body);
        seed(p,l,data,seat,vehicle.position().add(.65,1,seat*1.5));
    }
    static void seed(ServerPlayer p,ServerLevel l,Fleet data,int seat,net.minecraft.world.phys.Vec3 at)throws Exception{
        var type=ForgeRegistries.ENTITY_TYPES.getKeys().stream().filter(k->k.getNamespace().equals("workers")&&k.getPath().contains("fisher")).findFirst().orElseThrow();
        var worker=(Mob)ForgeRegistries.ENTITY_TYPES.getValue(type).create(l);
        // Workers 1.x workers are TamableAnimals; Workers 2.x workers are Recruits mobs with their own owner fields.
        if(worker instanceof TamableAnimal tame)tame.tame(p);
        else{
            worker.getClass().getMethod("setOwnerUUID",Optional.class).invoke(worker,Optional.of(p.getUUID()));
            worker.getClass().getMethod("setIsOwned",boolean.class).invoke(worker,true);
        }
        worker.setPos(at.x,at.y,at.z);
        UUID id=UUID.randomUUID();
        worker.getPersistentData().putUUID("HncCitizen",id);
        var row=new CompoundTag();row.putUUID("Id",id);row.putUUID("Town",p.getUUID());row.putUUID("Entity",worker.getUUID());
        row.putString("State","LOADED");row.putString("Role","WORKER");row.putString("Name","Crew "+seat);
        var job=new CompoundTag();job.putUUID("Id",UUID.randomUUID());job.putUUID("Employer",p.getUUID());job.putUUID("Parcel",UUID.randomUUID());
        job.putString("Profession",type.toString());row.put("Employment",job);
        var person=Class.forName(PopulationData.class.getName()+"$Citizen");
        var read=person.getDeclaredMethod("read",CompoundTag.class);read.setAccessible(true);
        var add=PopulationData.class.getDeclaredMethod("add",person);add.setAccessible(true);
        add.invoke(PopulationData.get(p.server),read.invoke(null,row));
        l.addFreshEntity(worker);
        // Production path: the same server handler the crew panel's Assign button reaches, used from beside the vehicle.
        var vehicle=l.getEntity(trip.body);
        var back=p.position();float yaw=p.getYRot(),pitch=p.getXRot();
        p.connection.teleport(vehicle.getX()+(at.x-vehicle.getX())*.5,Math.max(vehicle.getY(),at.y)+1,vehicle.getZ()+(at.z-vehicle.getZ())*.5,yaw,pitch);
        var process=Console.class.getDeclaredMethod("process",ServerPlayer.class,Console.Input.class);process.setAccessible(true);
        p.getPersistentData().remove("HnaCrewPacket");
        process.invoke(null,p,new Console.Input("assign",trip.vehicle,seat,Integer.toString(worker.getId())));
        p.connection.teleport(back.x,back.y,back.z,yaw,pitch);
        check(trip.crew.containsKey(seat),"panel assignment of "+worker.getClass().getSimpleName()+" to seat "+seat,trip.crew.size());
    }

    static void seedAt(ServerPlayer p,ServerLevel l,Fleet data,int seat,net.minecraft.world.phys.Vec3 at)throws Exception{seed(p,l,data,seat,at);}

    static void client(Minecraft mc){
        if(Boolean.getBoolean("hna.publicTrial")){
            PublicServiceTrial.client(mc);
            return;
        }
        if(Boolean.getBoolean("hna.fishingFleet")){FishingFleetTrial.client(mc);return;}
        var ship=NavalTestClient.vessel(mc);
        if(finished){
            if(frames++>0)GameplayCapture.close();
            mc.stop();return;
        }
        if(Boolean.getBoolean("hna.crewTransport")){TransportTrial.client(mc);return;}
        if(ship==null||ship.spec()==null)return;
        if(Boolean.getBoolean("hna.recruitTrial")&&!RecruitTrial.clientHelmVerified&&t>=90&&!ship.getPassengers().isEmpty()){
            var hs=ship.spec().stations().get(ship.stationsOfKind("helm").get(0));
            var helmGoal=ship.computePose(0).toWorld(hs.tx(),hs.ty(),hs.tz());
            for(Entity e:ship.getPassengers()){
                if("helm".equals(ship.seatKind(e))){
                    double err=e.position().distanceTo(helmGoal);
                    double headTop=e.getY()+e.getBbHeight();
                    double roofWorld=helmGoal.y+2.08;
                    log("HELM client {} pos {} goal {} err {} headTop {} roof {}",e.getUUID(),e.position(),helmGoal,err,headTop,roofWorld);
                    if(err<0.35 && headTop<roofWorld){
                        RecruitTrial.clientHelmVerified=true;
                    }
                }
            }
        }
        if(!Boolean.getBoolean("hna.recruitTrial")&&t>=76&&t<120){
            mc.options.hideGui=false;
            if(frames==0||!panel){
                panel=true;
                dev.zeorez.historicalnationsarsenal.network.HnaNetwork.sendToServer(new dev.zeorez.historicalnationsarsenal.crew.Console.Input("open",new UUID(0,0),0,""));
            }
            if(t>100 && !uiShot && mc.screen instanceof CrewScreen){NavalTestClient.shot("crew_panel");uiShot=true;}
        }else if(mc.screen instanceof CrewScreen)mc.setScreen(null);
        if(Boolean.getBoolean("hna.recruitTrial")||t>=120||t<76)mc.options.hideGui=true;
        NavalTestClient.look(mc,ship,-10,6,-15,0,2,-1);
        if(ship.net()>.75&&!shot){NavalTestClient.shot("crew_net");shot=true;}
        if(!awayShot&&ship.getZ()>12&&ship.getZ()<14&&ship.speed()>0){awayShot=true;NavalTestClient.shot("crew_away");}
        if(++frames<1700)GameplayCapture.frame(mc,"crew",frames);
    }
}
