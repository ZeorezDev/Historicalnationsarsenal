package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import java.util.UUID;

final class Personnel {
    static Fleet.Member lookup(Vehicle v,Mob mob,int i,UUID actor){
        if(!HncBridge.available()||mob==null||!mob.isAlive()||mob.isBaby()||i<0||i>=v.roles().size()
                ||!mob.getPersistentData().hasUUID("HncCitizen"))return null;
        try{return Registry.lookup(v,mob,i,actor);}
        catch(LinkageError|RuntimeException ex){return null;}
    }
    static boolean permits(ServerLevel l,BlockPos p,UUID actor,boolean storage){
        if(!l.hasChunkAt(p))return false;
        if(!HncBridge.available())return !storage&&HncBridge.canAssemble(l,p,actor);
        try{return Registry.permits(l,p,actor,storage);}
        catch(LinkageError|RuntimeException e){return false;}
    }
    /** Workers 1.x workers are TamableAnimals; Workers 2.x workers are Recruits PathfinderMobs with their own getOwnerUUID. */
    static UUID owner(Mob mob){
        if(mob instanceof net.minecraft.world.entity.TamableAnimal t)return t.getOwnerUUID();
        try{return mob.getClass().getMethod("getOwnerUUID").invoke(mob) instanceof UUID u?u:null;}
        catch(ReflectiveOperationException|LinkageError|RuntimeException e){return null;}
    }
    private static class Registry {
        static Fleet.Member lookup(Vehicle v,Mob mob,int i,UUID actor){
            var server=mob.getServer();
            var citizen=dev.zeorez.historicalnations.population.PopulationMilitary.byEntity(server,mob.getUUID()).orElse(null);
            if(citizen==null||!citizen.id().equals(mob.getPersistentData().getUUID("HncCitizen"))
                    ||!citizen.status().name().equals("LOADED")||!citizen.adult())return null;
            boolean passenger=v.roles().get(i).equals("passenger");
            if(citizen.kind().name().equals("SOLDIER")){
                var enlisted=dev.zeorez.historicalnations.military.MilitaryData.get(server).soldierByEntity(mob.getUUID());
                if(enlisted==null||!enlisted.citizen.equals(citizen.id())||!enlisted.status.name().equals("ACTIVE")
                    ||!HncBridge.canCommandMilitary(server,enlisted.nation,actor)
                    ||!VehicleOwnership.get(server).entry(v.id()).flatMap(e->VehicleOwnership.side(server,e))
                        .filter(enlisted.nation::equals).isPresent())return null;
            }else if(v.military()&&!passenger)return null;
            else if(citizen.employed()){
                if(!actor.equals(owner(mob)))return null;
            }else if(!passenger||HncBridge.town(server,citizen.town()).filter(t->actor.equals(t.mayor())).isEmpty())return null;
            return new Fleet.Member(citizen.id(),mob.getUUID(),citizen.name(),i);
        }
        static boolean permits(ServerLevel l,BlockPos p,UUID actor,boolean storage){
            var w=dev.zeorez.historicalnations.core.WorldRegistry.get(l.getServer());
            var dim=l.dimension().location();
            if(dev.zeorez.historicalnations.war.WarProtection.isInsideAnyFlagNoBuildZone(w,dim,p))return false;
            if(storage&&w.shops.atChest(dim,p)!=null)return false;
            if(!dev.zeorez.historicalnations.property.ParcelProtection.permitsActor(l,p,actor,"INTERACT",l.getBlockState(p)))return false;
            if(w.territory(new dev.zeorez.historicalnations.core.Territory.Location(dim,p.getX()>>4,p.getZ()>>4))!=null)return true;
            return HncBridge.canAssemble(l,p,actor);
        }
    }
}
