package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import mcinterface1201.*;
import minecrafttransportsimulator.entities.components.*;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.jsondefs.*;
import minecrafttransportsimulator.packloading.PackParser;
import minecrafttransportsimulator.systems.ConfigSystem;
import net.minecraft.client.*;
import net.minecraft.core.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.*;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import java.nio.file.*;
import java.util.*;

/**
 * Development camera, active only with -Dhna.fleetgallery=(file). Each line is one stand on a superflat world:
 *   shot id [variable=1 ...]      the vehicle with its crew aboard from several sides, then the driver's own view
 *   film name seconds id [+id] [*part] [variable=1 ...]   a driving take, saved as numbered frames for ffmpeg
 * Pictures are grabbed from the game's own frame buffer into screenshots/. Never runs on players' clients.
 */
@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID,bus=Mod.EventBusSubscriber.Bus.FORGE,value=Dist.CLIENT)
public final class DevFleetGallery {
    private DevFleetGallery() {}
    private static final String FILE=System.getProperty("hna.fleetgallery","");
    private static final int Y=-61,ROW=14;
    private static List<String> lines;
    private static int at=-1,t,wait;
    private static volatile Stand stand;
    private static final class Stand {
        final List<EntityVehicleF_Physics> cars=new ArrayList<>();final List<UUID> crew=new ArrayList<>();
        boolean ready,seen;String error="";double length=4,height=2;Vec3 pos;
    }

    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
        if(FILE.isEmpty()||e.phase!=TickEvent.Phase.END)return;
        var mc=Minecraft.getInstance();
        if(mc.level==null||mc.player==null||mc.getSingleplayerServer()==null)return;
        try{run(mc);}catch(Throwable ex){HistoricalNationsArsenal.LOGGER.error("[gallery] FAILED at {}",at<0?"start":lines.get(at),ex);Runtime.getRuntime().halt(1);}
    }
    private static void run(Minecraft mc)throws Exception{
        if(lines==null){
            if(++wait<60)return;
            lines=Files.readAllLines(Path.of(FILE)).stream().filter(s->!s.isBlank()).toList();
            mc.options.hideGui=true;mc.options.fov().set(50);mc.options.pauseOnLostFocus=false;
            mc.getSingleplayerServer().execute(()->{
                var p=mc.getSingleplayerServer().getPlayerList().getPlayers().get(0);p.setGameMode(GameType.SPECTATOR);
                var l=p.serverLevel();l.setDayTime(5000);
                l.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DOMOBSPAWNING).set(false,l.getServer());
                l.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(false,l.getServer());
            });
            at=0;t=0;
        }
        if(at>=lines.size()){HistoricalNationsArsenal.LOGGER.info("[gallery] FINISHED");Runtime.getRuntime().halt(0);}
        String[] w=lines.get(at).trim().split("\\s+");
        t++;
        boolean film=w[0].equals("film");
        double x=ROW*(at%8)-49,z=film?300+0*at:40*(at/8)+20;
        if(t==1){
            stand=null;
            // a client standing in an unloaded chunk reports no position, so far places are reached from the server side
            if(film)mc.getSingleplayerServer().execute(()->{var p=mc.getSingleplayerServer().getPlayerList().getPlayers().get(0);p.teleportTo(p.serverLevel(),x+4,Y+4,z+6,180,20);});
            else look(mc,new Vec3(x+4,Y+4,z+6),new Vec3(x,Y+1,z));
            mc.options.setCameraType(CameraType.FIRST_PERSON);
        }
        if(t==(at==0?30:film?20:3))mc.getSingleplayerServer().execute(()->build(mc,w,film?x:x,z,film));
        var s=stand;
        if(s==null||!s.ready){if(t>400)throw new IllegalStateException("stand never ready");return;}
        if(!s.error.isEmpty()){HistoricalNationsArsenal.LOGGER.error("[gallery] {}: {}",lines.get(at),s.error);next(mc);return;}
        if(wait>0){if(at==0&&wait++<160)return;wait=0;t=100;}
        int k=t-100;
        if(film)film(mc,w,s,k);else shots(mc,w,s,k);
    }
    private static void next(Minecraft mc){
        var s=stand;at++;t=0;wait=1;stand=null;
        if(s!=null)mc.getSingleplayerServer().execute(()->{for(var c:s.cars)c.remove();
            for(var u:s.crew){var m=mc.getSingleplayerServer().overworld().getEntity(u);if(m!=null)m.discard();}});
    }
    /** The spectator's place is decided by the client, so the camera moves without server round trips. */
    private static void look(Minecraft mc,Vec3 from,Vec3 to){
        var d=to.subtract(from);
        float yaw=(float)Math.toDegrees(Math.atan2(-d.x,d.z)),pitch=(float)Math.toDegrees(Math.atan2(-d.y,d.horizontalDistance()));
        mc.player.getAbilities().flying=true;mc.player.setDeltaMovement(Vec3.ZERO);
        mc.player.setPos(from.x,from.y-mc.player.getEyeHeight(),from.z);
        mc.player.setYRot(yaw);mc.player.setXRot(pitch);mc.player.setYHeadRot(yaw);
    }
    private static void grab(Minecraft mc,String name){Screenshot.grab(mc.gameDirectory,name,mc.getMainRenderTarget(),m->{});}

    private static void shots(Minecraft mc,String[] w,Stand s,int k){
        String id=w[1].substring(w[1].indexOf('.')+1)+(w.length>2?"_"+w[2].split("=")[0]:"");
        double r=Math.max(3.1,s.length*.92+1.1),h=s.height;var c=s.pos.add(0,h*.45,0);
        // the client needs a moment to build a model it draws for the first time
        int first=at==0?60:16;
        Vec3[] from={c.add(-r*.78,h*.35+.5,r*.80),c.add(r*.80,h*.45+.7,-r*.78),c.add(-r*1.12,h*.1+.2,0)};
        for(int i=0;i<3;i++){
            if(k==first+i*7)look(mc,from[i],c);
            if(k==first+i*7+6)grab(mc,id+"_"+"abc".charAt(i)+".png");
        }
        int n=first+21;
        if(k==n)mc.getSingleplayerServer().execute(()->ride(mc,s));
        if(k==n+9&&mc.player.isPassenger()){mc.options.fov().set(70);}
        if(k==n+12){if(mc.player.isPassenger())grab(mc,id+"_d.png");}
        if(k==n+13){
            mc.options.fov().set(50);
            mc.getSingleplayerServer().execute(()->{var p=mc.getSingleplayerServer().getPlayerList().getPlayers().get(0);
                for(Object o:s.cars.get(0).allParts)if(o instanceof PartSeat q&&q.rider!=null&&q.rider.getID().equals(p.getUUID()))q.removeRider();p.setGameMode(GameType.SPECTATOR);});
        }
        if(k==n+18)next(mc);
    }
    private static void ride(Minecraft mc,Stand s){
        var p=mc.getSingleplayerServer().getPlayerList().getPlayers().get(0);
        for(Object o:s.cars.get(0).allParts)if(o instanceof PartSeat q&&q.placementDefinition.isController){
            if(q.rider!=null)q.removeRider();
            p.setGameMode(GameType.CREATIVE);p.setYRot(0);p.setXRot(12);
            q.setRider(WrapperEntity.getWrapperFor(p),true);return;
        }
    }

    private static double camYaw;
    private static void film(Minecraft mc,String[] w,Stand s,int k){
        int end=(int)(Double.parseDouble(w[2])*20);
        var v=s.cars.get(0);
        var local=WrapperWorld.getWrapperFor(mc.level).getEntity(v.uniqueUUID);
        if(!(local instanceof EntityVehicleF_Physics seen)){if(k>400)throw new IllegalStateException("vehicle not seen by the client");return;}
        var c=new Vec3(seen.position.x,seen.position.y+s.height*.5,seen.position.z);
        double yaw=Math.toRadians(seen.orientation.angles.y);
        // the film starts once the vehicle is in sight
        if(!s.seen){s.seen=true;t=99;return;}
        double want=yaw+Math.toRadians(k<end/2?-128:-52),step=Math.IEEEremainder(want-camYaw,Math.PI*2);
        camYaw=k<2?want:camYaw+step*.035;
        double r=s.length*1.25+2.6;
        look(mc,c.add(Math.sin(camYaw)*r,s.height*.45+.7,Math.cos(camYaw)*r),c);
        boolean still=Arrays.asList(w).contains("still");
        if(k==0){camYaw=want;mc.getSingleplayerServer().execute(()->{for(var q:s.cars)q.parkingBrakeVar.setTo(still?1:0,true);for(Object o:v.engines)dev.zeorez.historicalnationsarsenal.crew.VehicleServices.start((PartEngine)o);});}
        mc.getSingleplayerServer().execute(()->{
            if(k==55)for(int i=3;i<w.length;i++)if(w[i].contains("="))v.getOrCreateVariable(w[i].split("=")[0]).setTo(Double.parseDouble(w[i].split("=")[1]),true);
            if(still||k<60)return;
            for(Object o:v.engines)if(((PartEngine)o).currentGearVar.currentValue==0)((PartEngine)o).shiftUp();
            boolean halt=k>end-40;
            v.throttleVar.setTo(halt?0:1,true);v.brakeVar.setTo(halt?1:0,true);
            double turn=Arrays.asList(w).contains("straight")?0:12*Math.sin((k-60)/26.);
            v.rudderInputVar.setTo(turn,true);
        });
        if(k>=20&&k%2==0)grab(mc,String.format("film_%s_%04d.png",w[1],(k-20)/2));
        if(k>=end)next(mc);
    }

    // ---- server side of a stand -----------------------------------------------------------------------------------
    private static void set(ServerLevel l,double x,int y,double z,BlockState b){l.setBlock(BlockPos.containing(x,y,z),b,2);}
    private static void build(Minecraft mc,String[] w,double x,double z,boolean film){
        var s=new Stand();
        try{
            var p=mc.getSingleplayerServer().getPlayerList().getPlayers().get(0);var l=p.serverLevel();
            String[] ids;String tool="";
            if(film){
                var list=new ArrayList<String>();
                for(int i=3;i<w.length;i++){if(w[i].startsWith("*"))tool=w[i].substring(1);else if(w[i].contains("."))list.add(w[i].replace("+",""));}
                ids=list.toArray(String[]::new);
                boolean fire=Arrays.asList(w).contains("fire"),field=!tool.isEmpty()||Arrays.asList(w).contains("roll=1");
                for(int dz=-14;dz<120;dz++)for(int dx=-9;dx<=9;dx++){
                    for(int q=1;q<5;q++)if(!l.getBlockState(BlockPos.containing(x+dx,Y+q,z+dz)).isAir())set(l,x+dx,Y+q,z+dz,Blocks.AIR.defaultBlockState());
                    BlockState b=field?Blocks.GRASS_BLOCK.defaultBlockState():Math.abs(dx)<=4?Blocks.GRAY_CONCRETE.defaultBlockState():Blocks.GRASS_BLOCK.defaultBlockState();
                    if(!field&&dz>=34&&dz<44)b=Blocks.COARSE_DIRT.defaultBlockState();
                    if(!field&&dz>=62&&dz<68)b=Blocks.WATER.defaultBlockState();
                    set(l,x+dx,Y,z+dz,b);set(l,x+dx,Y-1,z+dz,Blocks.STONE.defaultBlockState());
                    if(!field&&!fire&&dz>=48&&dz<56&&Math.abs(dx)<=6)set(l,x+dx,Y+1,z+dz,dz<50||dz>=54?Blocks.SMOOTH_STONE_SLAB.defaultBlockState():Blocks.GRAY_CONCRETE.defaultBlockState());
                    if(fire&&dz>=9&&dz<12&&dx>=-7&&dx<=-3){set(l,x+dx,Y,z+dz,Blocks.NETHERRACK.defaultBlockState());set(l,x+dx,Y+1,z+dz,Blocks.FIRE.defaultBlockState());}
                }
            }else{
                ids=new String[]{w[1]};
                for(int dz=-5;dz<=5;dz++)for(int dx=-3;dx<=3;dx++)set(l,x+dx,Y,z+dz,Blocks.SMOOTH_STONE.defaultBlockState());
            }
            double pz=z;
            for(int i=0;i<ids.length;i++){
                if(i>0){
                    var def=(JSONVehicle)PackParser.getItem(ids[i].substring(0,ids[i].indexOf('.')),ids[i].substring(ids[i].indexOf('.')+1)).definition;
                    var a=s.cars.get(i-1);double hitch=0,hook=0;
                    for(Object o:a.definition.connectionGroups){var g=(JSONConnectionGroup)o;if(g.isHitch&&!"hna_recovery".equals(g.connections.get(0).type))hitch=g.connections.get(0).pos.z;}
                    for(Object o:def.connectionGroups){var g=(JSONConnectionGroup)o;if(g.isHookup&&!"hna_recovery".equals(g.connections.get(0).type))hook=g.connections.get(0).pos.z;}
                    pz=a.position.z+hitch-hook-.2;
                }
                s.cars.add(place(l,p,ids[i],x,pz));
            }
            var v=s.cars.get(0);s.pos=new Vec3(v.position.x,v.position.y,v.position.z);
            double zmin=0,zmax=0,ymax=1;
            for(Object o:v.definition.collisionGroups)for(Object q:((JSONCollisionGroup)o).collisions){var b=(JSONCollisionBox)q;
                zmin=Math.min(zmin,b.pos.z-b.width/2);zmax=Math.max(zmax,b.pos.z+b.width/2);ymax=Math.max(ymax,b.pos.y+b.height/2);}
            s.length=Math.max(zmax,-zmin);s.height=ymax;
            if(ids.length>1){
                var m=AEntityG_Towable.class.getDeclaredMethod("handleConnectionRequest",AEntityE_Interactable.class,int.class);m.setAccessible(true);
                m.invoke(v,v,0);
            }
            if(!tool.isEmpty()){
                int i=0,slot=-1;for(Object o:v.definition.parts){if(((JSONPartDefinition)o).types.contains("effector_gb_implement"))slot=i;i++;}
                v.addPartFromStack(PackParser.getItem("hna_gb",tool).getNewStack(null),null,slot,false,false);
            }
            if(!film)for(int i=2;i<w.length;i++){var q=w[i].split("=");(q[0].equals("rudder")?v.rudderInputVar:v.getOrCreateVariable(q[0])).setTo(Double.parseDouble(q[1]),true);}
            for(Object o:v.engines)if(o instanceof PartEngine e){
                var kinds=ConfigSystem.settings.fuel.fuels.get(e.definition.engine.fuelType);
                v.fuelTank.manuallySet("","",0);v.fuelTank.fill(kinds.containsKey("diesel")?"diesel":"gasoline","wildcard",40000,true);
            }
            for(Object o:v.allParts){
                if(o instanceof PartInteractable b&&b.tank!=null&&!v.definition.systemName.contains("tank")){b.tank.manuallySet("","",0);b.tank.fill("water","minecraft",20000,true);}
                if(!(o instanceof PartSeat q))continue;
                var type=ForgeRegistries.ENTITY_TYPES.getValue(new ResourceLocation("recruits","recruit"));
                var m=(Mob)type.create(l);m.setPos(x,Y+1,z);m.setNoAi(true);m.setPersistenceRequired();m.setSilent(true);
                l.addFreshEntity(m);s.crew.add(m.getUUID());
                q.setRider(WrapperEntity.getWrapperFor(m),true);
            }
            if(film)for(Object o:v.engines){
                var kinds=(Map<?,?>)minecrafttransportsimulator.systems.ConfigSystem.settings.fuel.fuels.get(((PartEngine)o).definition.engine.fuelType);
                v.fuelTank.manuallySet("","",0);v.fuelTank.fill(String.valueOf(kinds.keySet().iterator().next()),"wildcard",v.fuelTank.getMaxLevel(),true);
            }
        }catch(Throwable ex){s.error=String.valueOf(ex);HistoricalNationsArsenal.LOGGER.error("[gallery]",ex);}
        s.ready=true;stand=s;
    }
    private static EntityVehicleF_Physics place(ServerLevel l,ServerPlayer p,String id,double x,double z){
        var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation("mts",id));
        if(item==null||item==Items.AIR)throw new IllegalStateException("no item mts:"+id);
        var known=new HashSet<UUID>();
        for(var v:WrapperWorld.getWrapperFor(l).getEntitiesOfType(EntityVehicleF_Physics.class))known.add(v.uniqueUUID);
        float yaw=p.getYRot(),head=p.getYHeadRot();
        p.setYRot(90);p.setYHeadRot(90);boolean build=p.getAbilities().mayBuild;p.getAbilities().mayBuild=true;
        var stack=new ItemStack(item);var held=p.getMainHandItem();p.setItemInHand(InteractionHand.MAIN_HAND,stack);
        var at=BlockPos.containing(x,Y,z);
        stack.useOn(new UseOnContext(p,InteractionHand.MAIN_HAND,new net.minecraft.world.phys.BlockHitResult(Vec3.atCenterOf(at).add(0,.5,0),Direction.UP,at,false)));
        p.getAbilities().mayBuild=build;p.setItemInHand(InteractionHand.MAIN_HAND,held);p.setYRot(yaw);p.setYHeadRot(head);
        for(var v:WrapperWorld.getWrapperFor(l).getEntitiesOfType(EntityVehicleF_Physics.class))if(!known.contains(v.uniqueUUID))return v;
        throw new IllegalStateException("not placed: "+id);
    }
}
