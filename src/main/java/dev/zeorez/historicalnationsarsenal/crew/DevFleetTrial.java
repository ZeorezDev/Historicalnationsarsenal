package dev.zeorez.historicalnationsarsenal.crew;

import com.google.gson.*;
import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.*;
import minecrafttransportsimulator.baseclasses.*;
import minecrafttransportsimulator.entities.components.*;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.jsondefs.*;
import minecrafttransportsimulator.packloading.PackParser;
import minecrafttransportsimulator.systems.ConfigSystem;
import net.minecraft.core.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.*;
import net.minecraftforge.common.util.*;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import java.nio.file.*;
import java.util.*;

/**
 * Development acceptance trial on a dedicated server, active only with -Dhna.fleettrial=(file of lanes). Every line of the
 * file is one lane of a superflat world: "pack.id" drives a vehicle, "a+b" couples a trailer, "a^b" takes a casualty in
 * tow, "a*part" works a field, "a!job" runs a service. Results go to fleettrial.json for tools/british_vehicles/fleet_trial.py.
 */
@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class DevFleetTrial {
    private DevFleetTrial() {}
    private static final String FILE=System.getProperty("hna.fleettrial","");
    private static final boolean AGAIN=Boolean.getBoolean("hna.fleettrial.again");
    /** With -Dhna.fleettrial.players=N the lanes wait for N real players; the first rides in lane one, the others fly beside it. */
    private static final int PLAYERS=Integer.getInteger("hna.fleettrial.players",0);
    private static final StringBuilder sync=new StringBuilder();
    private static int hold;
    private static final int Y=-61,GAP=16;
    private static final List<Lane> lanes=new ArrayList<>();
    private static int time;
    private static long began;
    private static FakePlayer hand;

    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent e){
        if(FILE.isEmpty()||e.phase!=TickEvent.Phase.END)return;
        try{run(e.getServer().overworld());}
        catch(Throwable ex){HistoricalNationsArsenal.LOGGER.error("[fleet] FAILED",ex);e.getServer().halt(false);}
    }
    private static void run(ServerLevel l)throws Exception{
        time++;
        if(time==1){
            hand=FakePlayerFactory.get(l,new GameProfile(UUID.fromString("5b1f0d5e-7b0e-4a77-9c9e-3c8f2f7a1b11"),"FleetTrial"));
            l.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DOMOBSPAWNING).set(false,l.getServer());
            l.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(false,l.getServer());
            l.setDayTime(6000);
            int i=0;
            for(String s:Files.readAllLines(Path.of(FILE)))if(!s.isBlank())lanes.add(new Lane(s.trim(),GAP*i++));
            for(var lane:lanes)for(int cx=(lane.x-8)>>4;cx<=(lane.x+8)>>4;cx++)for(int cz=-3;cz<=10;cz++)l.setChunkForced(cx,cz,true);
            return;
        }
        if(AGAIN){
            // entity files load in the background: count only when every lane chunk has delivered its vehicles
            boolean all=true;
            for(var lane:lanes)for(int cx=(lane.x-8)>>4;cx<=(lane.x+8)>>4;cx++)for(int cz=-3;cz<=10;cz++)all&=l.areEntitiesLoaded(net.minecraft.world.level.ChunkPos.asLong(cx,cz));
            if(all||time>6000){if(hold==0)HistoricalNationsArsenal.LOGGER.info("[fleet] entities loaded {} at tick {}",all,time);if(++hold==100)again(l);}
            return;
        }
        if(time<40)return;
        if(time<40+lanes.size()){lanes.get(time-40).build(l);return;}
        if(PLAYERS>0&&!escort(l))return;
        if(began==0)began=System.nanoTime();
        boolean busy=false;
        for(var lane:lanes)if(!lane.done){
            busy=true;
            try{lane.step(l);}catch(Throwable ex){lane.fail(ex.toString());HistoricalNationsArsenal.LOGGER.error("[fleet] {}",lane.spec,ex);}
        }
        if(time%200==0)HistoricalNationsArsenal.LOGGER.info("[fleet] t={} tick={}ms lanes left {}",time,String.format(Locale.ROOT,"%.1f",l.getServer().getAverageTickTime()),lanes.stream().filter(x->!x.done).count());
        if(!busy){
            var out=new JsonObject();var a=new JsonArray();
            for(var lane:lanes)a.add(lane.out);
            out.add("lanes",a);out.add("fleet",census(l));out.addProperty("tickMillis",l.getServer().getAverageTickTime());
            if(PLAYERS>0)Files.writeString(Path.of("sync-server.txt"),sync);
            Files.writeString(Path.of("fleettrial.json"),new GsonBuilder().setPrettyPrinting().create().toJson(out));
            HistoricalNationsArsenal.LOGGER.info("[fleet] FINISHED");
            l.getServer().halt(false);
        }
    }
    private static boolean escort(ServerLevel l){
        var all=l.getServer().getPlayerList().getPlayers();
        if(hold==0&&all.size()<PLAYERS)return false;
        if(all.isEmpty())throw new IllegalStateException("players left");
        var lead=lanes.get(0);
        double z=lead.cars.isEmpty()?0:lead.cars.get(0).position.z;
        for(var p:all){
            if(hold==0){p.setGameMode(net.minecraft.world.level.GameType.CREATIVE);p.getAbilities().flying=true;p.onUpdateAbilities();}
            if(!p.isPassenger()&&hold%5==0)p.teleportTo(l,lead.x+GAP*.5,Y+4,z,90,15);
        }
        if(hold++<120)return false;
        if(l.getGameTime()%5==0){
            for(var lane:lanes)for(var v:lane.cars)if(v.isValid)sync.append(line(l,v));
            for(var p:all)sync.append(String.format(Locale.ROOT,"P %d %s %.3f %.3f %.3f %b%n",l.getGameTime(),p.getScoreboardName(),p.getX(),p.getY(),p.getZ(),p.isPassenger()));
        }
        return true;
    }
    /** One vehicle at one game tick; the watching clients of tools/british_vehicles/multi.py write the same line. */
    public static String line(net.minecraft.world.level.Level l,EntityVehicleF_Physics v){
        double turn=0,steer=0;
        for(Object o:v.allParts)if(o instanceof PartGroundDevice g){turn=g.angularVelocity;break;}
        steer=v.rudderInputVar.currentValue;
        boolean on=false;double rpm=0;for(Object o:v.engines){on=((PartEngine)o).running;rpm=((PartEngine)o).rpm;}
        return String.format(Locale.ROOT,"V %d %s %s %.3f %.3f %.3f %.2f %.2f %.2f %.4f %.1f %b %.0f %.0f%n",l.getGameTime(),v.uniqueUUID,v.definition.systemName,v.position.x,v.position.y,v.position.z,
            Mth.wrapDegrees(v.orientation.angles.y),Mth.wrapDegrees(v.orientation.angles.x),Mth.wrapDegrees(v.orientation.angles.z),turn,steer,on,rpm,v.fuelTank.getFluidLevel());
    }
    /** After a restart: every vehicle, its owner, its load and its couplings as they were saved. */
    private static void again(ServerLevel l)throws Exception{
        Files.writeString(Path.of("fleettrial2.json"),new GsonBuilder().setPrettyPrinting().create().toJson(census(l)));
        HistoricalNationsArsenal.LOGGER.info("[fleet] FINISHED");l.getServer().halt(false);
    }
    private static JsonObject census(ServerLevel l){
        var all=new JsonObject();var data=VehicleOwnership.get(l.getServer());
        for(var v:WrapperWorld.getWrapperFor(l).getEntitiesOfType(EntityVehicleF_Physics.class)){
            var o=new JsonObject();o.addProperty("id",v.definition.systemName);
            o.addProperty("owner",data.entry(v.uniqueUUID).map(x->x.owner().toString()).orElse(""));
            int n=0;double f=0;int parts=0;
            for(Object p:v.allParts){parts++;if(p instanceof PartInteractable q){
                if(q.inventory!=null){var h=TruckHold.of(q.inventory);for(int i=0;i<h.getSlots();i++)n+=h.getStackInSlot(i).getCount();}
                if(q.tank!=null)f+=q.tank.getFluidLevel();}}
            o.addProperty("items",n);o.addProperty("fluid",Math.round(f));o.addProperty("parts",parts);o.addProperty("fuel",Math.round(v.fuelTank.getFluidLevel()));
            o.addProperty("towed",v.towedByConnection==null?"":v.towedByConnection.towingVehicle.uniqueUUID.toString());
            all.add(v.uniqueUUID.toString(),o);
        }
        return all;
    }

    private static final class Lane {
        final String spec;final int x;final JsonObject out=new JsonObject();
        final List<EntityVehicleF_Physics> cars=new ArrayList<>();
        final List<Mob> crew=new ArrayList<>();
        String[] ids;String join="",job="",tool="";
        int t,mark,phase;boolean done;
        double z0,lastY,lastZ,top,jump,mark2,yaw0,best,turned,lastYaw;Vec3 goal;
        Lane(String s,int x){
            spec=s;this.x=x;out.addProperty("spec",s);
            if(s.contains("!")){job=s.substring(s.indexOf('!')+1);s=s.substring(0,s.indexOf('!'));}
            if(s.contains("*")){tool=s.substring(s.indexOf('*')+1);s=s.substring(0,s.indexOf('*'));}
            for(char c:s.toCharArray())if(c=='+'||c=='^')join+=c;
            ids=s.split("[+^]");
        }
        void put(String k,double v){out.addProperty(k,Math.round(v*1000)/1000.);}
        void fail(String why){out.addProperty("error",why);done=true;}
        void set(ServerLevel l,int dx,int y,int z,BlockState b){l.setBlock(new BlockPos(x+dx,y,z),b,2);}
        void build(ServerLevel l){
            var road=Blocks.GRAY_CONCRETE.defaultBlockState();
            boolean soil=!tool.isEmpty()||job.equals("roll");
            for(int z=-30;z<=165;z++)for(int dx=-7;dx<=7;dx++){
                if(!soil||z<2)set(l,dx,Y,z,road);
                else if(Math.abs(dx)<=3&&z<70&&tool.contains("drill"))set(l,dx,Y,z,Blocks.FARMLAND.defaultBlockState().setValue(FarmBlock.MOISTURE,7));
                else if(Math.abs(dx)<=3&&z<70&&tool.contains("mower")){set(l,dx,Y,z,Blocks.FARMLAND.defaultBlockState().setValue(FarmBlock.MOISTURE,7));set(l,dx,Y+1,z,Blocks.WHEAT.defaultBlockState().setValue(CropBlock.AGE,7));}
                if(soil||!job.isEmpty())continue;
                int up=z>=56&&z<63||z>=70&&z<77?1:z>=63&&z<70?2:0;
                for(int k=1;k<=up;k++)set(l,dx,Y+k,z,road);
                if(z>=53&&z<56)set(l,dx,Y+1,z,Blocks.SMOOTH_STONE_SLAB.defaultBlockState());
            }
        }
        EntityVehicleF_Physics place(ServerLevel l,String id,double dx,double z){
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation("mts",id));
            if(item==null||item==Items.AIR)throw new IllegalStateException("no item mts:"+id);
            var known=new HashSet<UUID>();
            for(var v:WrapperWorld.getWrapperFor(l).getEntitiesOfType(EntityVehicleF_Physics.class))known.add(v.uniqueUUID);
            hand.setPos(x+dx,Y+1,z);hand.setYRot(90);hand.setYHeadRot(90);
            var stack=new ItemStack(item);hand.setItemInHand(InteractionHand.MAIN_HAND,stack);
            var at=BlockPos.containing(x+dx,Y,z);
            stack.useOn(new UseOnContext(hand,InteractionHand.MAIN_HAND,new net.minecraft.world.phys.BlockHitResult(Vec3.atCenterOf(at).add(0,.5,0),Direction.UP,at,false)));
            for(var v:WrapperWorld.getWrapperFor(l).getEntitiesOfType(EntityVehicleF_Physics.class))if(!known.contains(v.uniqueUUID))return v;
            throw new IllegalStateException("not placed: "+id);
        }
        static double groupZ(EntityVehicleF_Physics v,boolean hitch,boolean recovery){
            for(Object o:v.definition.connectionGroups){var g=(JSONConnectionGroup)o;
                if((hitch?g.isHitch:g.isHookup)&&"hna_recovery".equals(g.connections.get(0).type)==recovery)return g.connections.get(0).pos.z;}
            throw new IllegalStateException(v.definition.systemName+" has no "+(hitch?"hitch":"hookup")+(recovery?" for recovery":""));
        }
        static int group(EntityVehicleF_Physics v,boolean recovery){
            int i=0;for(Object o:v.definition.connectionGroups){var g=(JSONConnectionGroup)o;if(g.isHitch&&"hna_recovery".equals(g.connections.get(0).type)==recovery)return i;i++;}
            return -1;
        }
        void fuel(EntityVehicleF_Physics v){
            for(Object o:v.engines)if(o instanceof PartEngine e){
                var kinds=ConfigSystem.settings.fuel.fuels.get(e.definition.engine.fuelType);
                String f=kinds.containsKey("diesel")?"diesel":kinds.containsKey("gasoline")?"gasoline":kinds.keySet().iterator().next();
                v.fuelTank.clear();v.fuelTank.manuallySet("","",0);
                v.fuelTank.fill(f,"wildcard",v.fuelTank.getMaxLevel(),true);
                out.addProperty("fuel",f);return;
            }
        }
        double dist(){return cars.get(0).position.z-z0;}
        double yaw(){return cars.get(0).orientation.angles.y;}
        void gear(EntityVehicleF_Physics v,int want){
            for(Object o:v.engines)if(o instanceof PartEngine e){
                double g=e.currentGearVar.currentValue;
                if(want==0)e.shiftNeutral(); else if(want>0&&g<=0)e.shiftUp(); else if(want<0&&g>=0)e.shiftDown();
            }
        }
        void inputs(double throttle,double brake,double rudder){
            var v=cars.get(0);v.throttleVar.setTo(throttle,true);v.brakeVar.setTo(brake,true);v.rudderInputVar.setTo(rudder,true);
        }
        void next(){phase++;mark=t;mark2=cars.get(0).position.z;}

        void step(ServerLevel l)throws Exception{
            t++;
            if(t==1){
                double z=0.5;
                var first=place(l,ids[0],.5,z);cars.add(first);
                for(int i=1;i<ids.length;i++){
                    var before=cars.get(i-1);boolean rec=join.charAt(i-1)=='^';
                    // find the drawbar offset from a throwaway definition read, then place at the right distance
                    var def=(JSONVehicle)PackParser.getItem(ids[i].substring(0,ids[i].indexOf('.')),ids[i].substring(ids[i].indexOf('.')+1)).definition;
                    double hook=0;for(Object o:def.connectionGroups){var g=(JSONConnectionGroup)o;if(g.isHookup&&"hna_recovery".equals(g.connections.get(0).type)==rec)hook=g.connections.get(0).pos.z;}
                    z=before.position.z+groupZ(before,true,rec)-hook-.4;
                    if(rec&&before.definition.motorized.isTrailer){   // drawn up behind the ramps of a low loader
                        double rear=0;for(Object o:before.definition.collisionGroups)for(Object q:((JSONCollisionGroup)o).collisions){var b=(JSONCollisionBox)q;rear=Math.min(rear,b.pos.z-b.width/2);}
                        z=before.position.z+rear-hook-.5;}
                    cars.add(place(l,ids[i],.5,z));
                }
                return;
            }
            var v=cars.get(0);
            if(v.outOfHealth)out.addProperty("destroyed",true);
            if(!job.isEmpty()){service(l,v);return;}
            if(t==40){
                put("settleY",v.position.y-(Y+1));
                put("grounded",v.groundDeviceCollective.groundedGroundDevices.size());
                int wheels=0,seats=0,held=0;
                if(PLAYERS>0&&this==lanes.get(0)){
                    PartSeat free=null;for(Object o:v.allParts)if(o instanceof PartSeat s&&!s.placementDefinition.isController&&s.rider==null)free=s;
                    if(free!=null)out.addProperty("player",free.setRider(WrapperEntity.getWrapperFor(l.getServer().getPlayerList().getPlayers().get(0)),true));
                }
                for(Object o:v.allParts)if(o instanceof PartGroundDevice g)wheels++;
                put("wheels",wheels);put("settlePitch",Mth.wrapDegrees(v.orientation.angles.x));put("settleRoll",Mth.wrapDegrees(v.orientation.angles.z));
                put("settleDrift",Math.hypot(v.position.x-(x+.5),v.position.z-.5));
                for(var c:cars)for(Object o:c.allParts){
                    if(o instanceof PartSeat s&&s.rider==null){
                        seats++;Villager m=EntityType.VILLAGER.create(l);m.setPos(x,Y+1,-8);m.setPersistenceRequired();
                        l.addFreshEntity(m);
                        if(s.setRider(WrapperEntity.getWrapperFor(m),true)){held++;if(s.placementDefinition.isController&&c==v)crew.add(0,m);else crew.add(m);}
                    }
                    if(o instanceof PartInteractable p&&p.inventory!=null){var h=TruckHold.of(p.inventory);
                        h.insertItem(0,new ItemStack(Items.COBBLESTONE,h.getSlotLimit(0)>=64?64:16),false);
                        if(tool.contains("drill"))for(int i=1;i<Math.min(4,h.getSlots());i++)h.insertItem(i,new ItemStack(Items.WHEAT_SEEDS,64),false);}
                }
                put("seats",seats);put("boarded",held);
                for(int i=1;i<cars.size();i++){
                    var a=cars.get(i-1);
                    var m=AEntityG_Towable.class.getDeclaredMethod("handleConnectionRequest",AEntityE_Interactable.class,int.class);m.setAccessible(true);
                    m.invoke(a,a,group(a,join.charAt(i-1)=='^'));
                }
                if(cars.size()>1)out.addProperty("chain",String.join(" | ",cars.stream().map(c->String.format(Locale.ROOT,"%s z %.1f y %.2f towed by %s",c.definition.systemName,c.position.z,c.position.y-Y-1,c.towedByConnection==null?"-":c.towedByConnection.towingVehicle.definition.systemName)).toList()));
                if(cars.size()>1)out.addProperty("coupled",cars.stream().skip(1).allMatch(c->c.towedByConnection!=null));
                if(!tool.isEmpty()){
                    int i=0,slot=-1;for(Object o:v.definition.parts){if(((JSONPartDefinition)o).types.contains("effector_gb_implement"))slot=i;i++;}
                    var made=v.addPartFromStack(PackParser.getItem("hna_gb",tool).getNewStack(null),null,slot,false,false);
                    out.addProperty("fitted",made!=null);
                }
                if(v.engines.isEmpty()){done=true;return;}
                fuel(v);
            }
            if(t<60)return;
            if(t==60){
                for(var c:cars)c.parkingBrakeVar.setTo(0,true);
                for(Object o:v.engines)dev.zeorez.historicalnationsarsenal.crew.VehicleServices.start((PartEngine)o);
                return;
            }
            if(v.engines.isEmpty()){fail("engine lost in phase "+phase+" after "+t);return;}
            var engine=(PartEngine)v.engines.get(0);if(phase>0&&engine.temp>out.keySet().stream().filter("hottest"::equals).mapToDouble(q->out.get(q).getAsDouble()).findFirst().orElse(0))put("hottest",engine.temp);
            if(phase==0){
                if(engine.running&&!out.has("started"))put("started",t-60);
                if(t==150){
                    if(!engine.running){fail("engine did not start");return;}
                    int seated=0;double low=9,high=-9;
                    for(var m:crew)if(m.isPassenger()){seated++;low=Math.min(low,m.getY()-Y-1);high=Math.max(high,m.getY()-Y-1);}
                    put("seated",seated);put("seatLow",low);put("seatHigh",high);
                    if(!tool.isEmpty())v.getOrCreateVariable("implement_down").setTo(1,true);
                    gear(v,1);
                }
                if(t==165){next();z0=lastZ=v.position.z;lastY=v.position.y;yaw0=yaw();}
                return;
            }
            double dy=v.position.y-lastY,dz=v.position.z-lastZ;lastY=v.position.y;lastZ=v.position.z;
            int k=t-mark;turned+=Mth.wrapDegrees(yaw()-lastYaw);lastYaw=yaw();
            switch(phase){
                case 1 -> {   // straight ahead over the steps
                    gear(v,1);inputs(tool.isEmpty()?1:.5,0,0);
                    if(k==20)put("firstMove",dist());
                    if(dist()<44){best=Math.max(best,dz);if(dist()<25)put("t25",k);}
                    else if(!out.has("speed")){put("speed",best*20);put("k44",k);put("gear",engine.currentGearVar.currentValue);put("rpm",engine.rpm);}
                    if(dist()>=44){top=Math.max(top,v.position.y-(Y+1));jump=Math.max(jump,Math.abs(dy));}
                    if(dist()>(tool.isEmpty()?84:58)||k>1100){
                        if(!out.has("speed"))put("speed",best*20);
                        put("distance",dist());put("climbed",top);put("jump",jump);put("lateral",v.position.x-(x+.5));put("heading",Mth.wrapDegrees(yaw()-yaw0));
                        put("exitSpeed",dz*20);
                        if(!tool.isEmpty())v.getOrCreateVariable("implement_down").setTo(0,true);
                        next();
                    }
                }
                case 2 -> {   // brake to a stand
                    inputs(0,1,0);
                    if(Math.abs(dz)<.004&&k>5||k>300){put("brakeDistance",v.position.z-mark2);put("brakeTicks",k);next();}
                }
                case 3 -> {   // backwards
                    gear(v,-1);inputs(k>10?.6:0,k>10?0:1,0);
                    if(k==110){put("reverse",v.position.z-mark2);next();}
                }
                case 4 -> {inputs(0,1,0);if(k>50){gear(v,0);gear(v,1);turned=0;next();}}
                case 5 -> {   // steering answers the same way in every vehicle
                    gear(v,1);
                    inputs(.6,0,k<=60?20:-20);
                    if(k==60){put("steerPlus",turned);turned=0;}
                    if(k==130){put("steerMinus",turned);next();}
                }
                case 6 -> {   // the crew adapter takes the wheel
                    if(k==1){
                        inputs(0,1,0);
                        for(var c:cars.subList(1,cars.size())){
                            var a=c.towedByConnection;
                            if(!c.isValid)out.addProperty("lost",c.definition.systemName);put("couplingGap",a==null?99:a.hitchCurrentPosition.distanceTo(a.hookupCurrentPosition));
                        }
                        if(crew.isEmpty()||cars.size()>1){finish(l);return;}
                    }
                    if(k<40){inputs(0,1,0);return;}
                    var body=(Entity)null;
                    for(var e:l.getEntitiesOfClass(BuilderEntityExisting.class,new AABB(v.position.x-3,v.position.y-3,v.position.z-3,v.position.x+3,v.position.y+3,v.position.z+3)))
                        if(Road.find(e) instanceof Road r&&r.car==v)body=e;
                    if(body==null){fail("no crew adapter");return;}
                    var road=(Road)Road.find(body);
                    if(k==40){goal=new Vec3(x+.5+2,v.position.y,v.position.z+24);out.addProperty("military",road.military());out.addProperty("role",VehicleServices.role(v));
                        out.addProperty("hold",road.hold()!=null);out.addProperty("roles",String.join(",",road.roles()));}
                    double left=road.distance(goal);
                    if(k==640)out.addProperty("npcEnd",String.format(Locale.ROOT,"at %.1f %.1f %.1f yaw %.0f v %.2f throttle %.2f brake %.2f rudder %.1f gear %.0f rpm %.0f parked %b",v.position.x-x,v.position.y-Y-1,v.position.z,yaw(),v.velocity,v.throttleVar.currentValue,v.brakeVar.currentValue,v.rudderInputVar.currentValue,engine.currentGearVar.currentValue,engine.rpm,v.parkingBrakeVar.isActive)+String.format(Locale.ROOT," pitch %.0f roll %.0f",v.orientation.angles.x,v.orientation.angles.z)+v.allBlockCollisionBoxes.stream().filter(b->!b.collidingBlockPositions.isEmpty()).map(b->String.format(Locale.ROOT," box(%.2f %.2f %.2f)x%d",b.localCenter.x,b.localCenter.y,b.localCenter.z,b.collidingBlockPositions.size())).collect(java.util.stream.Collectors.joining()));
                    if(left<3.5||k>640){put("npcLeft",left);put("npcTicks",k-40);road.stop();next();return;}
                    String why=road.drive(crew.get(0),goal,Fleet.Policy.PASS);
                    if(!why.isEmpty())out.addProperty("npcNote",why);
                }
                default -> {if(k>30)finish(l);}
            }
        }
        void finish(ServerLevel l){
            int seated=0,items=0,seeds=0;for(var m:crew)if(m.isPassenger()&&m.isAlive())seated++;
            for(var c:cars)for(Object o:c.allParts)if(o instanceof PartInteractable p&&p.inventory!=null){
                var h=TruckHold.of(p.inventory);
                for(int i=0;i<h.getSlots();i++){var s=h.getStackInSlot(i);if(s.is(Items.COBBLESTONE))items+=s.getCount();else seeds+=s.getCount();}}
            put("seatedEnd",seated);put("cargo",items);put("other",seeds);put("health",cars.get(0).damageVar.currentValue);
            if(!tool.isEmpty()){
                int farm=0,wheat=0,gone=0;
                for(int z=2;z<70;z++)for(int dx=-3;dx<=3;dx++){
                    var b=l.getBlockState(new BlockPos(x+dx,Y,z));var c=l.getBlockState(new BlockPos(x+dx,Y+1,z));
                    if(b.is(Blocks.FARMLAND))farm++;
                    if(c.is(Blocks.WHEAT)){if(((CropBlock)Blocks.WHEAT).isMaxAge(c))gone++;else wheat++;}
                }
                put("farmland",farm);put("sown",wheat);put("standing",gone);
            }
            for(var c:cars){c.throttleVar.setTo(0,true);c.parkingBrakeVar.setTo(1,true);for(Object o:c.engines)((PartEngine)o).magnetoVar.setTo(0,true);}
            for(var m:crew){m.stopRiding();m.discard();}
            done=true;
        }

        // ---- services -------------------------------------------------------------------------------------------
        TruckHold hold(EntityVehicleF_Physics v){var p=VehicleServices.part(v,false);return p==null?null:TruckHold.of(p.inventory);}
        static int count(TruckHold h,Item i){int n=0;if(h!=null)for(int s=0;s<h.getSlots();s++)if(h.getStackInSlot(s).is(i))n+=h.getStackInSlot(s).getCount();return n;}
        void trip(ServerLevel l,EntityVehicleF_Physics v){
            var trip=new Fleet.Trip();trip.actor=hand.getUUID();trip.vehicle=v.uniqueUUID;trip.body=v.uniqueUUID;trip.dim=l.dimension().location().toString();trip.name="trial";
            Fleet.get(l.getServer()).trips.put(v.uniqueUUID,trip);
        }
        void service(ServerLevel l,EntityVehicleF_Physics v){
            switch(job){
                case "fuel" -> {
                    if(t==20){var o=place(l,"hna_gb.gb_austin_10",5.5,.5);cars.add(o);}
                    if(t==40){fuel(v);var o=cars.get(cars.size()-1);
                        var b=VehicleServices.part(v,true);b.tank.clear();b.tank.fill("gasoline","wildcard",30000,true);
                        v.parkingBrakeVar.setTo(1,true);o.parkingBrakeVar.setTo(1,true);best=b.tank.getFluidLevel()+o.fuelTank.getFluidLevel();}
                    if(t==540){var o=cars.get(cars.size()-1);var b=VehicleServices.part(v,true);
                        put("target",o.fuelTank.getFluidLevel());put("source",b.tank.getFluidLevel());put("before",best);
                        o.fuelTank.manuallySet("","",0);cars.remove(o);done=true;}
                }
                case "repair" -> {
                    if(t==20)cars.add(place(l,"hna_de.de_opel_blitz",6.5,.5));
                    if(t==40){hold(v).insertItem(0,new ItemStack(Items.IRON_INGOT,10),false);v.parkingBrakeVar.setTo(1,true);
                        cars.get(1).damageVar.setTo(38,true);cars.get(1).parkingBrakeVar.setTo(1,true);}
                    if(t==240){put("target",cars.get(1).damageVar.currentValue);put("iron",count(hold(v),Items.IRON_INGOT));done=true;}
                }
                case "treat" -> {
                    if(t==40){
                        var kit=new ItemStack(ForgeRegistries.ITEMS.getValue(new ResourceLocation("historical_nations_arsenal","gb_medical")));
                        hold(v).insertItem(0,kit,false);
                        for(Object o:v.allParts)if(o instanceof PartSeat s&&!s.placementDefinition.isController&&crew.isEmpty()){
                            Villager m=EntityType.VILLAGER.create(l);m.setPos(x,Y+1,-6);l.addFreshEntity(m);m.setHealth(4);s.setRider(WrapperEntity.getWrapperFor(m),true);crew.add(m);}
                    }
                    if(t==280){put("target",crew.get(0).getHealth());var h=hold(v);put("wear",h.getStackInSlot(0).getDamageValue());crew.get(0).stopRiding();crew.get(0).discard();done=true;}
                }
                case "fire" -> {
                    if(t==40){
                        for(int i=0;i<12;i++){set(l,-5+i%4,Y,8+i/4,Blocks.NETHERRACK.defaultBlockState());set(l,-5+i%4,Y+1,8+i/4,Blocks.FIRE.defaultBlockState());}
                        var b=VehicleServices.part(v,true);
                        if(b!=null){b.tank.clear();b.tank.fill("water","minecraft",3000,true);}
                        else for(int dx=2;dx<=4;dx++)for(int dz=-1;dz<=1;dz++)set(l,dx,Y,dz,Blocks.WATER.defaultBlockState());
                        v.getOrCreateVariable("pump").setTo(1,true);
                    }
                    if(t==200){int n=0;for(int i=0;i<12;i++)if(l.getBlockState(new BlockPos(x-5+i%4,Y+1,8+i/4)).is(Blocks.FIRE))n++;
                        put("fires",n);var b=VehicleServices.part(v,true);put("water",b==null?-1:b.tank.getFluidLevel());v.getOrCreateVariable("pump").setTo(0,true);done=true;}
                }
                case "tip" -> {
                    if(t==40){var h=hold(v);for(int i=0;i<3;i++)h.insertItem(i,new ItemStack(Items.GRAVEL,Math.min(64,h.getSlotLimit(i))),false);
                        put("before",count(hold(v),Items.GRAVEL));v.getOrCreateVariable("tip").setTo(1,true);}
                    if(t==160){int n=0;double far=0;for(var i:l.getEntitiesOfClass(ItemEntity.class,new AABB(x-8,Y-1,-20,x+8,Y+5,20)))if(i.getItem().is(Items.GRAVEL)){n+=i.getItem().getCount();far=i.getZ()-v.position.z;}
                        put("ground",n);put("left",count(hold(v),Items.GRAVEL));put("where",far);v.getOrCreateVariable("tip").setTo(0,true);done=true;
                        for(var i:l.getEntitiesOfClass(ItemEntity.class,new AABB(x-8,Y-1,-20,x+8,Y+5,20)))i.discard();}
                }
                case "roll" -> {
                    if(t==40){fuel(v);trip(l,v);v.parkingBrakeVar.setTo(0,true);dev.zeorez.historicalnationsarsenal.crew.VehicleServices.start((PartEngine)v.engines.get(0));v.getOrCreateVariable("roll").setTo(1,true);}
                    if(t>140){gear(v,1);inputs(.8,0,0);}
                    if(t==700){inputs(0,1,0);v.parkingBrakeVar.setTo(1,true);int n=0;for(int z=2;z<90;z++)for(int dx=-3;dx<=3;dx++)if(l.getBlockState(new BlockPos(x+dx,Y,z)).is(Blocks.DIRT_PATH))n++;
                        put("path",n);put("distance",v.position.z-.5);Fleet.get(l.getServer()).trips.remove(v.uniqueUUID);done=true;}
                }
                case "lift" -> {
                    if(t==20){trip(l,v);double z=VehicleServices.part(v,false).placementDefinition.pos.z+v.position.z+1.2;goal=new Vec3(x+.5,Y+1.5,z);
                        l.setBlock(BlockPos.containing(goal),Blocks.CHEST.defaultBlockState(),3);
                        var chest=(net.minecraft.world.Container)l.getBlockEntity(BlockPos.containing(goal));
                        for(int i=0;i<5;i++)chest.setItem(i,new ItemStack(Items.IRON_INGOT,64));}
                    if(t==60)v.getOrCreateVariable("lift").setTo(1,true);
                    if(t==100){put("pallet",count(hold(v),Items.IRON_INGOT));v.getOrCreateVariable("lift").setTo(0,true);}
                    if(t==140){var chest=(net.minecraft.world.Container)l.getBlockEntity(BlockPos.containing(goal));
                        put("chest",chest.countItem(Items.IRON_INGOT));put("left",count(hold(v),Items.IRON_INGOT));Fleet.get(l.getServer()).trips.remove(v.uniqueUUID);done=true;}
                }
                default -> fail("unknown job "+job);
            }
        }
    }
}
