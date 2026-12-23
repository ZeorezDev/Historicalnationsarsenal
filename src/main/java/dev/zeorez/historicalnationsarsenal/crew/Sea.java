package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.naval.*;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.items.wrapper.InvWrapper;
import java.util.*;

record Sea(NavalVessel body,List<Integer> seats) implements Vehicle {
    Sea(NavalVessel ship){this(ship,new ArrayList<>());
        seats.addAll(ship.stationsOfKind("helm"));
        seats.addAll(ship.stationsOfKind("deckhand"));
        for(int i=0;i<ship.spec().stations().size();i++){
            String k=ship.spec().stations().get(i).kind();
            if(k.startsWith("seat")||k.equals("gun"))seats.add(i);
        }
        seats.addAll(ship.stationsOfKind("engineer"));
        seats.addAll(ship.stationsOfKind("cargohand"));
    }
    public List<String> roles(){
        return seats.stream().map(i->switch(body.spec().stations().get(i).kind()){
            case "helm"->"captain";
            case "deckhand"->body.spec().fishing()?"fisher":"sailor";
            case "gun"->"gunner";
            case "engineer"->"engineer";
            case "cargohand"->"cargohand";
            default->"passenger";
        }).toList();
    }
    public boolean boardPassenger(net.minecraft.server.level.ServerPlayer p){return body.boardPaidSeat(p);}
    public boolean military(){return !body.spec().category().equals("civilian");}
    public double range(){return Math.max(4,body.spec().beam()*.5+2);}
    public double radius(){return Math.max(2.5,body.spec().beam()*.48);}
    public boolean aboard(Entity e,int i){
        return e.getVehicle()==body && i>=0&&i<seats.size()&&seats.get(i).equals(body.seats().get(e.getUUID()));
    }
    public net.minecraft.world.phys.AABB footprint(){return body.getBoundingBox();}
    public boolean mount(Mob e,int i){return i>=0&&i<seats.size()&&body.boardCrew(e,seats.get(i));}
    public double fuel(){return body.fuel();}
    public double speed(){return Math.abs(body.speed());}
    public double condition(){return body.flag(NavalVessel.SINKING)?0:body.health()/body.spec().health();}
    public InvWrapper hold(){return new InvWrapper(body.cargo());}
    public void stop(){body.crewHelm(null,0,0);}
    public String drive(Mob operator,Vec3 goal,Fleet.Policy policy){
        if(!aboard(operator,0))return "needcrew";
        if(fuel()<=0)return "fuel";
        if(condition()<=0)return "damage";
        var s=body.spec();
        Vec3 diff=goal.subtract(body.position());
        double error=Mth.wrapDegrees(Math.toDegrees(Math.atan2(-diff.x,diff.z))-body.yawDegrees());
        boolean reverse=Math.abs(error)>125;
        if(reverse)error=Mth.wrapDegrees(error+180);
        double lead=body.yawRate()*(15+s.mass()/50);
        int rudder=Math.abs(error-lead)<2?0:(error>lead?-1:1)*(reverse?-1:1);
        double braking=speed()*speed()/Math.max(.0001,s.accel()*1.1);
        boolean slow=distance(goal)<braking+10 || Math.abs(error)>17;
        var level=body.level();
        for(double d=0;d<=Math.min(24,4+braking);d+=1.5){
            for(double side:new double[]{-.48,0,.48}){
                Vec3 at=body.pose().toWorld(side*s.beam(),-s.draft()+.05,(reverse?-1:1)*(s.length()*.48+d));
                var pos=BlockPos.containing(at);
                if(!level.hasChunkAt(pos))return "unloaded";
                if(!level.getFluidState(pos).is(FluidTags.WATER)&&!(s.icebreaker()>0&&body.ice(pos)))return "blocked";
                if(s.icebreaker()==0&&body.frozen(BlockPos.containing(at.x,body.getY()-.4,at.z)))return "ice";
            }
        }
        body.crewHelm(operator,reverse?(slow?-1:-2):(slow?1:3),rudder);
        return "";
    }
}
