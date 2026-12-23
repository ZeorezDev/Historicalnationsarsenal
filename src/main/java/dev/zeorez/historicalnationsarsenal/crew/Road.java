package dev.zeorez.historicalnationsarsenal.crew;

import mcinterface1201.*;
import minecrafttransportsimulator.entities.instances.*;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;
import java.lang.reflect.Field;
import java.util.*;

final class Road implements Vehicle {
    /** Ground vehicle packs NPC crews may drive: German (v0.9), Soviet (v0.12) and British (v0.13). */
    static final Set<String> PACKS=Set.of("hna_de","hna_su","hna_gb");
    private static final Field LINK;
    static {
        try{LINK=BuilderEntityExisting.class.getDeclaredField("entity");LINK.setAccessible(true);}
        catch(ReflectiveOperationException ex){throw new ExceptionInInitializerError(ex);}
    }
    static Vehicle find(Entity e){
        if(e instanceof BuilderEntityExisting b)try {
            if(LINK.get(b) instanceof EntityVehicleF_Physics v && PACKS.contains(v.definition.packID)){
                Road r=new Road(b,v);
                if(!r.seats.isEmpty() && r.seats.get(0).placementDefinition.isController)return r;
            }
        } catch(IllegalAccessException ignored){}
        return null;
    }
    final Entity body;
    final EntityVehicleF_Physics car;
    final List<PartSeat> seats=new ArrayList<>();
    Road(Entity body,EntityVehicleF_Physics car){
        this.body=body;this.car=car;
        for(Object p:car.allParts)if(p instanceof PartSeat s)seats.add(s);
        seats.sort(Comparator.comparing(s->!s.placementDefinition.isController));
    }
    public Entity body(){return body;}
    public UUID id(){return car.uniqueUUID;}
    public boolean military(){
        // the British pack states it in the catalogue: kits of the MILITARY factory sector
        if(car.definition.packID.equals("hna_gb"))return dev.zeorez.historicalnationsarsenal.content.ContentRegistry.catalog().get(car.definition.systemName)
            .map(d->"MILITARY".equals(d.gameplay().getString("sector",""))).orElse(false);
        return dev.zeorez.historicalnationsarsenal.compat.mts.TankMount.supports(car) || car.definition.systemName.matches("de_(pz_.*|tiger.*|panther.*|stug.*|251_.*|vw_type82|horch_901|bmw_r75)"
        +"|su_(gaz_m1_nkvd|gaz_61|gaz_aa|gaz_mm|gaz_aaa|gaz_55|gaz_aaa_prm|gaz_63|zis_5|zis_6|zis_6_bz35|yag_10|zis_151|studebaker_us6"
        +"|gaz_64|gaz_67|gaz_67b|kommunar|s_60|s_65|pmz_a750_sidecar|tiz_am600_sidecar|m72|m72_sidecar)");}
    public List<String> roles(){
        var tank=dev.zeorez.historicalnationsarsenal.vehicle.TankSpecs.get(car.definition.systemName);
        return seats.stream().map(s->{
            if(s.placementDefinition.isController)return "driver";
            if(tank!=null){
                var p=s.placementDefinition.pos;
                if(tank.gunner()!=null&&tank.gunner().at(p.x,p.z))return "gunner";
                if(tank.commander()!=null&&tank.commander().at(p.x,p.z))return "commander";
                if(tank.loader()!=null&&tank.loader().at(p.x,p.z))return "loader";
                return tank.gunner()==null?"passenger":tank.id().startsWith("su_")?"crewman":"sailor";
            }
            return "passenger";
        }).toList();
    }
    public int occupants(){int n=0;for(PartSeat s:seats)if(s.rider!=null)n++;return n;}
    public boolean boardPassenger(net.minecraft.server.level.ServerPlayer p){
        if(p.isPassenger()||car.outOfHealth||car.lockedVar.isActive||speed()>.02)return false;
        var r=roles();
        for(int i=0;i<seats.size();i++){
            PartSeat s=seats.get(i);
            if(!s.placementDefinition.isController&&r.get(i).equals("passenger")&&s.rider==null)
                return s.setRider(WrapperEntity.getWrapperFor(p),true);
        }
        return false;
    }
    public void ejectPassenger(net.minecraft.server.level.ServerPlayer p){
        if(p.getVehicle() instanceof BuilderEntityLinkedSeat link&&link.entity instanceof PartSeat s)s.removeRider();
        else p.stopRiding();
    }
    public boolean aboard(Entity e,int i){return i>=0&&i<seats.size()&&seats.get(i).rider!=null&&e.getUUID().equals(seats.get(i).rider.getID());}
    public boolean mount(Mob e,int i){
        return i>=0&&i<seats.size()&&seats.get(i).rider==null&&seats.get(i).setRider(WrapperEntity.getWrapperFor(e),true);
    }
    public void leave(Mob e,int i){if(aboard(e,i))seats.get(i).removeRider();}
    public net.minecraftforge.items.IItemHandler hold(){
        for(Object p:car.allParts)if(p instanceof PartInteractable part&&part.inventory!=null
            &&(part.definition.systemName.startsWith("de_storage")||part.definition.systemName.startsWith("su_storage")||part.definition.systemName.startsWith("gb_storage")))return TruckHold.of(part.inventory);
        return null;
    }
    public double fuel(){return car.fuelTank.getFluidLevel();}
    public double speed(){return Math.abs(car.velocity);}
    public double condition(){return car.outOfHealth?0:1;}
    public void stop(){
        if(seats.get(0).rider instanceof minecrafttransportsimulator.mcinterface.IWrapperPlayer)return;
        car.throttleVar.setTo(0,true);car.rudderInputVar.setTo(0,true);
        car.brakeVar.setTo(1,true);car.parkingBrakeVar.setTo(1,true);
        for(Object o:car.engines)if(o instanceof PartEngine e){
            e.shiftNeutral();e.magnetoVar.setTo(0,true);
        }
    }
    public String drive(Mob operator,Vec3 goal,Fleet.Policy type){
        if(!aboard(operator,0))return "needcrew";
        if(car.outOfHealth||car.engines.isEmpty())return "damage";
        for(PartSeat seat:seats)if(seat.placementDefinition.isController&&seat.rider instanceof minecrafttransportsimulator.mcinterface.IWrapperPlayer)
            return "denied";
        if(fuel()<=0)return "fuel";
        var h=car.headingVector;
        Vec3 delta=goal.subtract(body.position());
        double error=Mth.wrapDegrees(Math.toDegrees(Math.atan2(delta.x,delta.z)-Math.atan2(h.x,h.z)));
        boolean back=Math.abs(error)>115 && distance(goal)<22;
        if(back)error=Mth.wrapDegrees(error+180);
        double width=Math.max(0.65,Math.min(2.4,car.encompassingBox.widthRadius));
        int ahead=(int)Math.ceil(Math.min(14,2+Math.max(width,car.encompassingBox.depthRadius)+speed()*12));
        var level=body.level();
        for(int i=1;i<=ahead;i++)for(double side:new double[]{-width+.18,0,width-.18}){
            int d=back?-i:i;
            var at=BlockPos.containing(car.position.x+h.x*d+h.z*side,car.position.y+.6,car.position.z+h.z*d-h.x*side);
            if(!level.hasChunkAt(at))return "unloaded";
            if(level.getBlockState(at.below(2)).isAir()&&level.getBlockState(at.below()).isAir())return "blocked";
            if(!level.getFluidState(at).isEmpty()||!level.getBlockState(at.above()).getCollisionShape(level,at.above()).isEmpty())return "blocked";
        }
        car.parkingBrakeVar.setTo(0,true);
        boolean ready=false;
        for(Object o:car.engines)if(o instanceof PartEngine e){
            if(!e.running){if(!e.magnetoVar.isActive)VehicleServices.start(e);continue;}
            if(e.currentGearVar.currentValue*(back?-1:1)<0){if(speed()<.04)e.shiftNeutral();continue;}
            if(e.currentGearVar.currentValue==0){if(back)e.shiftDown();else e.shiftUp();}
            ready=true;
        }
        double limit=back?.10:distance(goal)<8||Math.abs(error)>22?.14:.36;
        car.brakeVar.setTo(!ready||speed()>limit+.05?1:0,true);
        car.throttleVar.setTo(ready&&speed()<limit?.62:0,true);
        car.rudderInputVar.setTo(Mth.clamp(error*(back?1:-1)*1.2,-37,37),true);
        return "";
    }
}
