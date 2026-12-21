package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import net.minecraft.world.entity.Mob;
import net.minecraft.server.level.ServerPlayer;
import static dev.zeorez.historicalnationsarsenal.crew.Fleet.*;

final class Expedition {
    static String tick(Fleet fleet,Trip t,Sea ship,Mob captain,ServerPlayer player){
        NavalVessel v=ship.body();
        if(!v.specId().equals("de_trawler")||!t.fishing())return "invalid";
        if(t.manual&&(player==null||player.getVehicle()!=v||!v.seatKind(player).equals("helm")))return "needcrew";
        if(t.mode==Mode.FISH){
            if(ship.distance(t.stops.get(t.stops.size()-1).pos().getCenter())>ship.radius()+1||!Fishery.water(v))return "water";
            if(t.timer>=CrewConfig.DURATION.get()||Fishery.full(ship)||Fishery.reserve(ship,t)){
                v.net(0);Routes.home(t);return "";
            }
            int hands=0;
            for(var m:t.crew.values())if(ship.roles().get(m.seat()).equals("fisher")){
                if(v.level() instanceof net.minecraft.server.level.ServerLevel l && l.getEntity(m.entity()) instanceof Mob worker
                    && ship.aboard(worker,m.seat()))hands++;
            }
            if(!t.manual&&hands==0)return "needcrew";
            if(!v.powerWinch())return "fuel";
            Fishery.cycle(fleet,t,ship,hands);
            t.timer+=5;
            if(Fishery.full(ship)){v.net(0);Routes.home(t);}
            return "";
        }
        if(t.mode==Mode.ROUTE&&Fishery.reserve(ship,t)){
            if(t.leg==0||ship.distance(t.stops.get(0).pos().getCenter())<=ship.radius())return "fuel";
            Routes.home(t);
        }
        if(t.mode==Mode.ROUTE&&Fishery.full(ship))Routes.home(t);
        var stop=t.stops.get(t.leg);
        String result=Routes.travel(t,ship,captain,stop.pos().getCenter(),stop.policy(),false);
        if(!result.equals("arrived"))return result;
        if(t.mode==Mode.HOME&&t.leg==0){
            // Buoyancy updates the dock sensor every ten ticks, after the hull finishes braking.
            if(ship.speed()>.009)return "";
            if(!v.flag(NavalVessel.DOCKED))return (t.timer+=5)>40?"dock":"";
            Routes.order(t,Mode.UNLOAD,0);
        }else if(stop.policy()==Policy.GROUND){
            if(!v.flag(NavalVessel.ANCHORED)||ship.speed()>.01)return "";
            Routes.order(t,Mode.FISH,t.leg);
        }else Routes.next(t);
        return "";
    }
}
