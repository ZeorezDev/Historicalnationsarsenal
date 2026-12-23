package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.crew.Fleet.*;

@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID)
public final class Dispatch {
    static boolean manager(MinecraftServer server,UUID id,UUID actor){
        return VehicleOwnership.get(server).entry(id).filter(e->VehicleOwnership.canManage(server,e,actor)).isPresent();
    }
    static Vehicle resolve(ServerLevel l,Trip t){
        if(t==null||!t.dim.equals(l.dimension().location().toString()))return null;
        var v=Vehicle.Adapters.find(l.getEntity(t.body));
        return v!=null&&v.id().equals(t.vehicle)?v:null;
    }
    static boolean capacity(Fleet data,Trip task){
        int active=0,fish=0;
        for(var t:data.trips.values())if(t!=task&&t.active()){
            active++;if(t.fishing())fish++;
        }
        return active<CrewConfig.ROUTES.get()&&(!task.fishing()||fish<CrewConfig.FISHING.get());
    }
    static void stop(Trip t,Vehicle vehicle,boolean pause){
        if(t.active())t.resume=t.mode;
        if(vehicle!=null){
            if(!t.manual)vehicle.stop();
            if(vehicle instanceof Sea sea)sea.body().net(0);
        }
        if(pause)t.mode=Mode.PAUSED;
        else {Routes.order(t,Mode.IDLE,0);t.manual=false;}
    }
    static void warn(Trip t,Vehicle v,String error){
        var p=v.body().getServer().getPlayerList().getPlayer(t.actor);
        if(!t.warning.equals(error)&&p!=null)p.displayClientMessage(Component.translatable("hna.crew."+error),false);
        if(!t.warning.equals(error))HistoricalNationsArsenal.LOGGER.info("Crew route \"{}\" of vehicle {} held: {}",t.name,t.vehicle,error);
        t.warning=error;
        if(error.equals("unloaded")){if(!t.manual)v.stop();return;}
        stop(t,v,true);
    }
    @SubscribeEvent public static void death(LivingDeathEvent event){
        if(!(event.getEntity().level() instanceof ServerLevel l)||!(event.getEntity() instanceof Mob))return;
        var data=Fleet.get(l.getServer());
        if(!data.assigned(event.getEntity().getUUID()))return;
        for(var t:data.trips.values())for(var m:List.copyOf(t.crew.values()))if(event.getEntity().getUUID().equals(m.entity())){
            if(t.active())stop(t,resolve(l,t),true);
            data.release(t,m.seat());return;
        }
    }
    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent event){
        if(event.phase!=TickEvent.Phase.END)return;
        var server=event.getServer();
        var data=Fleet.get(server);
        int tick=server.getTickCount();
        for(var it=data.trips.values().iterator();it.hasNext();){
            var t=it.next();
            if(!t.active()&&tick%200!=0)continue;
            if(VehicleOwnership.get(server).entry(t.vehicle).isEmpty()){
                for(int seat:List.copyOf(t.crew.keySet()))data.release(t,seat);
                it.remove();data.setDirty();continue;
            }
            if(!t.active()||Math.floorMod(t.vehicle.hashCode(),5)!=tick%5)continue;
            for(ServerLevel l:server.getAllLevels()){
                Vehicle v=resolve(l,t);
                if(v==null)continue;
                try{
                    String error=pulse(data,t,v,l);
                    if(!error.isEmpty())warn(t,v,error);
                    else t.warning="";
                }catch(RuntimeException|LinkageError error){
                    HistoricalNationsArsenal.LOGGER.error("Crew route {} suspended",t.vehicle,error);
                    warn(t,v,"invalid");
                }
                data.setDirty();break;
            }
        }
    }
    static String pulse(Fleet data,Trip t,Vehicle v,ServerLevel l){
        if(!manager(l.getServer(),t.vehicle,t.actor)||!Personnel.permits(l,v.body().blockPosition(),t.actor,false))return "denied";
        if(v.condition()<=0)return "damage";
        if(t.mode==Mode.ROUTE||t.mode==Mode.HOME){
            if(t.leg<0||t.leg>=t.stops.size())return "invalid";
            var d=t.stops.get(t.leg).pos().getCenter().subtract(v.body().position());
            if(d.lengthSqr()>0){
                var check=net.minecraft.core.BlockPos.containing(v.body().position().add(d.normalize().scale(Math.min(5,d.length()))));
                if(!l.hasChunkAt(check))return "unloaded";
                if(!Personnel.permits(l,check,t.actor,false))return "denied";
            }
        }
        Mob driver=null;boolean boarding=false;
        for(Member m:t.crew.values()){
            if(!(l.getEntity(m.entity()) instanceof Mob mob))return "unavailable";
            Member current=Personnel.lookup(v,mob,m.seat(),t.actor);
            if(current==null||!current.citizen().equals(m.citizen()))return "denied";
            if(m.seat()==0)driver=mob;
            if(!v.aboard(mob,m.seat())){
                if(t.mode!=Mode.BOARD)return "needcrew";
                Boarding.request(v,mob,m.seat(),t.actor);
                boarding=true;
            }
        }
        if(t.mode==Mode.BOARD){
            if(!boarding)t.mode=Mode.IDLE;
            else if((t.timer+=5)>Boarding.timeout())return "blocked";
            return "";
        }
        if(t.manual&&(!t.fishing()||driver!=null))return "invalid";
        if(driver==null&&!t.manual)return "needcrew";
        if(t.mode==Mode.FOLLOW)return Routes.follow(t,v,driver,l,id->{
            Vehicle target=Vehicle.Adapters.find(l.getEntity(id));
            return target!=null&&manager(l.getServer(),target.id(),t.actor)?target:null;
        });
        if(t.stops.isEmpty()||t.leg<0||t.leg>=t.stops.size())return "invalid";
        var s=t.stops.get(t.leg);
        if(t.mode==Mode.UNLOAD||t.mode==Mode.HAUL){
            boolean fish=t.mode==Mode.UNLOAD;
            if(fish&&(!(v instanceof Sea sea)||!sea.body().flag(NavalVessel.DOCKED)))return "dock";
            String status=Cargo.service(t,v,s,fish);
            if(!status.equals("done"))return status;
            if(fish){
                t.runs++;Routes.order(t,t.repeat?Mode.WAIT:Mode.IDLE,0);
            }else Routes.next(t);
            return "";
        }
        if(v.fuel()<=0)return "fuel";
        if(t.mode==Mode.WAIT){
            if((t.timer+=5)>=t.delay)Routes.order(t,Mode.ROUTE,t.leg);
            return "";
        }
        if(t.fishing()&&v instanceof Sea sea)
            return Expedition.tick(data,t,sea,driver,l.getServer().getPlayerList().getPlayer(t.actor));
        String r=Routes.travel(t,v,driver,s.pos().getCenter(),s.policy(),false);
        if(!r.equals("arrived"))return r;
        if(t.mode==Mode.ROUTE&&(s.policy()==Policy.LOAD||s.policy()==Policy.DROP)){
            Routes.order(t,Mode.HAUL,t.leg);
        }else {
            Routes.next(t);
            if(t.mode==Mode.ROUTE&&s.policy()!=Policy.PASS)t.mode=Mode.WAIT;
        }
        return "";
    }
}
