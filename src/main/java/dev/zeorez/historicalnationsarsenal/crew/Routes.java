package dev.zeorez.historicalnationsarsenal.crew;

import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;
import net.minecraft.server.level.ServerLevel;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.crew.Fleet.*;

/** Called every five game ticks. Only actual arrival can advance a stop. */
final class Routes {
    static void order(Trip t,Mode m,int leg){
        t.mode=m;t.leg=leg;t.timer=0;t.warning="";
        t.previous=Double.MAX_VALUE;t.stalled=0;
    }
    static void home(Trip t){
        order(t,Mode.HOME,Math.max(0,Math.min(t.stops.size()-1,t.leg-1)));
    }
    static void next(Trip t){
        if(t.mode==Mode.HOME){
            if(t.leg>0)order(t,Mode.HOME,t.leg-1);
            else order(t,Mode.IDLE,0);
        }else if(t.leg+1<t.stops.size())order(t,Mode.ROUTE,t.leg+1);
        else {
            t.runs++;
            order(t,t.repeat?Mode.WAIT:Mode.IDLE,0);
        }
    }
    static String travel(Trip t,Vehicle v,Mob driver,Vec3 goal,Policy policy,boolean follow){
        if(v.aircraft() && !follow && policy==Policy.PASS &&
                v.body().position().subtract(goal).horizontalDistance()<=v.radius()+2)return "arrived";
        double distance=v.distance(goal);
        if(distance<=(follow?Math.max(9,v.radius()*3):v.radius())){
            v.stop();
            if(v.speed()<.04&&!follow)return "arrived";
            t.stalled=0;
            return "";
        }
        if(t.manual)return "";
        if(Math.abs(t.previous-distance)>.2){t.stalled=0;t.previous=distance;}
        else if(++t.stalled>100)return "blocked";
        return v.drive(driver,goal,policy);
    }
    static String follow(Trip t,Vehicle v,Mob driver,ServerLevel world,java.util.function.Function<UUID,Vehicle> lookup){
        Vehicle target=lookup.apply(t.follow);
        if(target==null||target.body().level()!=world||target.id().equals(v.id()))return "unavailable";
        return travel(t,v,driver,target.body().position(),Policy.PASS,true);
    }
}
