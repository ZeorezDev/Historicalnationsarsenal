package dev.zeorez.historicalnationsarsenal.navaltest;

import dev.zeorez.historicalnationsarsenal.crew.*;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.registries.ForgeRegistries;
import static dev.zeorez.historicalnationsarsenal.navaltest.NavalTest.*;

final class TransportTrial {
    /** Aircraft of the cargo route. Large types load from a barrel sunk into the apron beside the tail, clear of the wing. */
    static final String PLANE=System.getProperty("hna.trialPlane","de_fi156");
    static final boolean SMALL=PLANE.equals("de_fi156");
    static BlockPos airBarrel(int z){return SMALL?new BlockPos(12,60,z):new BlockPos(13,59,z-6);}
    static Vehicle car,air;
    static Fleet.Trip road,flight;
    static double peakY;
    static int carId,airId;
    static Fleet.Trip configure(ServerPlayer p,ServerLevel l,Vehicle v,int x,int end,BlockPos from,BlockPos to)throws Exception{
        var data=Fleet.get(p.server);
        var r=new Fleet.Trip();r.vehicle=v.id();r.body=v.body().getUUID();r.actor=p.getUUID();
        r.dim=l.dimension().location().toString();r.name="Cargo test";
        VehicleOwnership.get(p.server).registerPlaced(v.id(),p.getUUID(),"test",l.getGameTime());
        data.trips.put(v.id(),r);CrewTrial.trip=r;
        CrewTrial.seed(p,l,data,0);
        r.mode=Fleet.Mode.BOARD;
        l.setBlock(from,Blocks.BARREL.defaultBlockState(),3);l.setBlock(to,Blocks.BARREL.defaultBlockState(),3);
        ((Container)l.getBlockEntity(from)).setItem(0,new ItemStack(Items.APPLE,13));
        r.stops.add(new Fleet.Stop(new BlockPos(x,60,0),from,Fleet.Policy.LOAD));
        r.stops.add(new Fleet.Stop(new BlockPos(x,60,end),to,Fleet.Policy.DROP));
        return r;
    }
    static void server(ServerPlayer p,ServerLevel l)throws Exception{
        if(t==30){
            p.setGameMode(net.minecraft.world.level.GameType.CREATIVE);p.getAbilities().flying=true;p.onUpdateAbilities();
            p.connection.teleport(-9,64,4,100,15);
            l.setDayTime(2000);
            for(int x=-22;x<24;x++)for(int z=-16;z<184;z++)
                l.setBlock(new BlockPos(x,59,z),(x==9&&z%7<4?Blocks.WHITE_CONCRETE:Blocks.STONE).defaultBlockState(),18);
        }
        if(t==90){
            for(Entity e:l.getAllEntities()){
                Vehicle v=Vehicle.Adapters.find(e);
                if(v!=null&&!v.aircraft()&&v.roles().contains("driver")){
                    car=v;carId=e.getId();
                    var field=mcinterface1201.BuilderEntityExisting.class.getDeclaredField("entity");field.setAccessible(true);
                    var mts=(minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics)field.get(e);
                    mts.fuelTank.fill("lava","minecraft",20000,true);
                    road=configure(p,l,v,-12,34,new BlockPos(-9,60,0),new BlockPos(-9,60,34));
                    log("TRUCK at {} fuel {} heading {} hold {}",e.position(),v.fuel(),mts.headingVector,v.hold());
                    break;
                }
            }
            var plane=ForgeRegistries.ENTITY_TYPES.getValue(ResourceLocation.parse("hna_aviation:"+PLANE)).create(l);
            plane.moveTo(9.5,60.1,.5,0,SMALL?-10.6f:0);l.addFreshEntity(plane);airId=plane.getId();
            var engine=(immersive_aircraft.entity.EngineVehicle)plane;
            for(var slot:engine.getInventoryDescription().getSlots("boiler"))engine.setItem(slot.index(),new ItemStack(Items.COAL,64));
            air=Vehicle.Adapters.find(plane);flight=configure(p,l,air,9,132,airBarrel(0),airBarrel(132));
        }
        if(t==145){
            check(road!=null&&car.body()!=null&&road.mode==Fleet.Mode.IDLE,"MTS board");
            check(air.body().getPassengers().size()>0,"air board");
            if(road!=null)road.mode=Fleet.Mode.ROUTE;
            flight.mode=Fleet.Mode.ROUTE;
        }
        if(t>=90){
            peakY=Math.max(peakY,air.body().getY());
            if(t%40==0)log("TRANSPORT {} road {} air {} peak {}",t,report(car,road),report(air,flight),peakY);
            if(t==246)p.connection.teleport(1,68,56,170,15);
            if(t==410)p.connection.teleport(1,68,106,170,15);
            if(t>1050||t>235&&(road==null||!road.active())&&!flight.active()){
                var dst=(Container)l.getBlockEntity(new BlockPos(-9,60,34));
                var src=(Container)l.getBlockEntity(new BlockPos(-9,60,0));
                check(road!=null&&road.deliveries==1&&car.body().getZ()>30&&dst.getItem(0).getCount()==13&&src.isEmpty(),"truck delivery",dst.getItem(0));
                check(peakY>64&&flight.runs==1&&air.body().onGround(),"air return to ground");
                var airDst=(Container)l.getBlockEntity(airBarrel(132));
                var airSrc=(Container)l.getBlockEntity(airBarrel(0));
                check(flight.deliveries==1&&airSrc.isEmpty()&&airDst.getItem(0).getCount()==13,"air cargo conservation",airDst.getItem(0));
                var pilot=(net.minecraft.world.entity.Mob)l.getEntity(flight.crew.get(0).entity());
                air.leave(pilot,0);
                check(!pilot.isPassenger()&&pilot.getPersistentData().getUUID("HncCitizen").equals(flight.crew.get(0).citizen()),"pilot disembarked with same citizen ID");
                CrewTrial.finished=true;
            }
        }
    }
    static String report(Vehicle v,Fleet.Trip r){
        if(v==null)return "missing";
        return r.mode+" "+r.warning+(v.body() instanceof immersive_aircraft.entity.EngineVehicle a?" engine "+a.getEngineTarget()+"/"+a.getEnginePower()+" onGround "+a.onGround():"")+" "+v.body().position()+" fuel "+v.fuel()+" speed "+v.speed();
    }
    static void client(Minecraft mc){
        int id=t<230||t>540?carId:airId;
        var e=mc.level.getEntity(id);
        if(e==null)return;
        var eye=e.position().add(SMALL||id==carId?new net.minecraft.world.phys.Vec3(-9,5,-11):new net.minecraft.world.phys.Vec3(-18,9,-22));
        if(NavalTestClient.camera==null)NavalTestClient.camera=new net.minecraft.world.entity.decoration.ArmorStand(mc.level,eye.x,eye.y,eye.z);
        var camera=NavalTestClient.camera;
        camera.moveTo(eye.x,eye.y,eye.z,-39,18);camera.setYHeadRot(-39);camera.setOldPosAndRot();
        mc.setCameraEntity(camera);mc.options.hideGui=true;
        if(t%80==0)NavalTestClient.shot("transport_"+t);
        GameplayCapture.frame(mc,"transport",++CrewTrial.frames);
    }
}
