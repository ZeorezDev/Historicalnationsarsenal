package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.crew.*;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.items.wrapper.InvWrapper;
import java.util.*;

record AirCrew(Aviation.Storch body) implements Vehicle {
    public boolean aircraft(){return true;}
    public boolean military(){return body.frame().armed();}
    public List<String> roles(){
        return body.frame().resolvedRoles();
    }
    public boolean boardPassenger(net.minecraft.server.level.ServerPlayer p){
        if(p.isPassenger()||!body.parkedSurface()||speed()>.04||body.getControllingPassenger()==null
                ||body.getPassengers().size()>=body.frame().seats())return false;
        // Seats, surface and speed are checked above; force only skips the three-second remount delay after another vehicle.
        body.ticketed=true;
        try{if(!p.startRiding(body,true))return false;}finally{body.ticketed=false;}
        if(body.getControllingPassenger()==p){p.stopRiding();return false;}
        return true;
    }
    public boolean aboard(Entity e,int seat){
        return e.getVehicle()==body && (seat==0?body.getControllingPassenger()==e:body.getControllingPassenger()!=e);
    }
    public boolean mount(Mob mob,int seat){
        if(!body.parkedSurface()||body.getPassengers().size()>=body.frame().seats()||(seat==0)!=body.getPassengers().isEmpty())return false;
        return mob.startRiding(body,true)&&aboard(mob,seat);
    }
    public InvWrapper hold(){
        var slots=body.getInventoryDescription().getSlots("inventory");
        if(slots.isEmpty())return null;
        return new InvWrapper(body){
            @Override public int getSlots(){return slots.size();}
            @Override public net.minecraft.world.item.ItemStack getStackInSlot(int i){return body.getItem(slots.get(i).index());}
            @Override public net.minecraft.world.item.ItemStack insertItem(int i,net.minecraft.world.item.ItemStack s,boolean sim){
                return new InvWrapper(body).insertItem(slots.get(i).index(),s,sim);
            }
            @Override public net.minecraft.world.item.ItemStack extractItem(int i,int amount,boolean sim){
                return new InvWrapper(body).extractItem(slots.get(i).index(),amount,sim);
            }
        };
    }
    public double range(){return Math.max(4,Math.max(body.frame().body(),body.frame().span()*.35)+2);}
    public double fuel(){return body.getFuelUtilization()*100;}
    public double speed(){return body.getDeltaMovement().horizontalDistance();}
    public double radius(){return Math.max(4,body.frame().length()*.6);}
    public double distance(Vec3 p){return body.parkedSurface()?Vehicle.super.distance(p):Math.max(radius()+1,Vehicle.super.distance(p));}
    public void stop(){
        if(body.getControllingPassenger() instanceof net.minecraft.world.entity.player.Player)return;
        body.setInputs(0,0,0);body.setEngineTarget(0);
    }
    public String drive(Mob pilot,Vec3 goal,Fleet.Policy type){
        if(!aboard(pilot,0))return "board";
        Vec3 diff=goal.subtract(body.position());
        double d=diff.horizontalDistance();
        double turn=Mth.wrapDegrees(Math.toDegrees(Math.atan2(-diff.x,diff.z))-body.getYRot());
        var ahead=body.position().add(Vec3.directionFromRotation(0,body.getYRot()).scale(16));
        if(!body.level().hasChunkAt(BlockPos.containing(ahead)))return "unloaded";
        boolean surface=body.parkedSurface();
        boolean arriving=type!=Fleet.Policy.PASS&&d<64;
        boolean taxi=surface&&(d<32||Math.abs(turn)>40);
        double height=goal.y+(arriving?Math.max(0,(d-14)*.205):22);
        float pitch=(float)Mth.clamp((body.getY()-height)*1.1,-13,9);
        if(surface)pitch=taxi?0:-11.5f;
        float input=Mth.clamp((pitch-body.getXRot())*.16f,-1,1);
        if(taxi)input=0;
        else if(surface)input=-1;
        body.setInputs((float)Mth.clamp(-turn*.1,-1,1),0,input);
        // Pulse the native motor on level ground or water and coast below the in-game lift threshold.
        body.setEngineTarget(taxi?(speed()>.13?0:1):arriving&&!surface?(d<22?0:.48f):1);
        return "";
    }
}
