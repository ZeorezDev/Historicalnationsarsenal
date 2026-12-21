package dev.zeorez.historicalnationsarsenal.crew;

import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.items.IItemHandler;
import java.util.*;

/** Adapters must actuate native inputs only. Seat zero is the operator. */
public interface Vehicle {
    final class Adapters {
        public static java.util.function.Function<Entity,Vehicle> aviation=e->null;
        public static Vehicle find(Entity e){
            if(e instanceof dev.zeorez.historicalnationsarsenal.naval.NavalVessel s && s.spec()!=null)return new Sea(s);
            if(e==null)return null;
            Vehicle a=aviation.apply(e);
            if(a!=null)return a;
            return net.minecraftforge.fml.ModList.get().isLoaded("mts")?Road.find(e):null;
        }
    }
    Entity body();
    default UUID id(){return body().getUUID();}
    List<String> roles();
    default boolean hasPassengers(){return roles().contains("passenger");}
    default int occupants(){return body().getPassengers().size();}
    default boolean boardPassenger(net.minecraft.server.level.ServerPlayer p){return false;}
    default void ejectPassenger(net.minecraft.server.level.ServerPlayer p){p.stopRiding();}
    boolean aboard(Entity e,int seat);
    boolean mount(Mob mob,int seat);
    default void leave(Mob mob,int seat){if(aboard(mob,seat))mob.stopRiding();}
    default Vec3 entry(){return body().position();}
    default double range(){return 4;}
    default double radius(){return 3;}
    default boolean within(Vec3 pos,double range){
        double r=range+radius();
        return body().getBoundingBox().inflate(range).contains(pos)||body().position().distanceToSqr(pos)<=r*r;
    }
    default boolean military(){return false;}
    default boolean aircraft(){return false;}
    double fuel();
    double speed();
    default double condition(){return body().isAlive()?1:0;}
    default IItemHandler hold(){return null;}
    void stop();
    String drive(Mob operator,Vec3 goal, Fleet.Policy type);
    default double distance(Vec3 target){return target.subtract(body().position()).horizontalDistance();}
    /** World-space footprint NPCs walk up to when boarding. Adapters with an exact hull box override it. */
    default net.minecraft.world.phys.AABB footprint(){
        var b=body().getBoundingBox();var c=body().position();double r=radius();
        return b.minmax(new net.minecraft.world.phys.AABB(c.x-r,b.minY,c.z-r,c.x+r,b.maxY,c.z+r));
    }
    /** Walk to the vehicle and take the seat; see {@link Boarding}. Returns true once seated. */
    default boolean board(Mob mob,int seat){return Boarding.request(this,mob,seat,null);}
}
