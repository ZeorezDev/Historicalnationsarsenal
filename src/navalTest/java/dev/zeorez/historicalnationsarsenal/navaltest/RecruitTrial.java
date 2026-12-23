package dev.zeorez.historicalnationsarsenal.navaltest;

import dev.zeorez.historicalnationsarsenal.crew.*;
import dev.zeorez.historicalnationsarsenal.naval.*;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import dev.zeorez.historicalnations.core.WorldRegistry;
import dev.zeorez.historicalnations.api.*;
import dev.zeorez.historicalnations.population.*;
import dev.zeorez.historicalnations.military.MilitaryData;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.Mob;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.navaltest.NavalTest.*;

/** Test-only HNC registry fixtures. All seat, command and transport checks use the main code. */
final class RecruitTrial {
    static UUID city=UUID.randomUUID(),nation=UUID.randomUUID();
    static UUID citizen=UUID.randomUUID(),gunnerCitizen=UUID.randomUUID(),subCitizen=UUID.randomUUID();
    static MilitaryData.Soldier soldier,gunnerSoldier,subSoldier;
    static Mob recruit,gunner,subCaptain;
    static NavalVessel uboat;
    static Fleet.Trip trip,subTrip;
    static boolean clientHelmVerified;

    @SuppressWarnings("unchecked")
    static void put(WorldRegistry w,String key,UUID id,Object value)throws Exception{
        var field=WorldRegistry.class.getDeclaredField(key);field.setAccessible(true);
        ((Map<UUID,Object>)field.get(w)).put(id,value);
    }

    static Mob enlist(ServerLevel l,MilitaryData military,UUID cid,String name,double x,double y,double z)throws Exception{
        String type="recruits:recruit";
        Mob m=(Mob)ForgeRegistries.ENTITY_TYPES.getValue(ResourceLocation.parse(type)).create(l);
        m.setPos(x,y,z);
        m.getPersistentData().putUUID("HncCitizen",cid);
        var row=new CompoundTag();row.putUUID("Id",cid);row.putUUID("Town",city);row.putUUID("Entity",m.getUUID());
        row.putString("State","LOADED");row.putString("Role","RECRUIT");row.putString("Name",name);row.putString("MilitaryClass",type);
        var person=Class.forName(PopulationData.class.getName()+"$Citizen");
        var read=person.getDeclaredMethod("read",CompoundTag.class);read.setAccessible(true);
        var add=PopulationData.class.getDeclaredMethod("add",person);add.setAccessible(true);
        add.invoke(PopulationData.get(l.getServer()),read.invoke(null,row));
        var begin=MilitaryData.class.getDeclaredMethod("begin",UUID.class,UUID.class,UUID.class,UUID.class,String.class,String.class);
        begin.setAccessible(true);
        var rec=(MilitaryData.Soldier)begin.invoke(military,cid,m.getUUID(),city,nation,type,name);
        rec.status=MilitaryData.Status.ACTIVE;
        l.addFreshEntity(m);
        if(cid.equals(citizen))soldier=rec;
        else if(cid.equals(gunnerCitizen))gunnerSoldier=rec;
        else subSoldier=rec;
        return m;
    }

    static String command(ServerPlayer p,Fleet.Trip tr,NavalVessel v,String key,int idx,String val)throws Exception{
        var method=Console.class.getDeclaredMethod("change",ServerPlayer.class,Fleet.class,Fleet.Trip.class,Vehicle.class,Console.Input.class);
        method.setAccessible(true);
        return (String)method.invoke(null,p,Fleet.get(p.server),tr,Vehicle.Adapters.find(v),
            new Console.Input(key,tr.vehicle,idx,val));
    }

    static boolean run(ServerPlayer p,ServerLevel l,int t)throws Exception{
        var military=MilitaryData.get(p.server);
        if(t==30){
            var w=WorldRegistry.get(p.server);
            put(w,"towns",city,new Town(city,"Kiel",p.getUUID()));
            put(w,"nations",nation,new Nation(nation,"Nordsee",city));
            put(w,"playerTowns",p.getUUID(),city);
            put(w,"townNations",city,nation);

            vessel=NavalRegistry.VESSEL.get().create(l);vessel.setup(HullSpec.get(NavalTest.hull("de_s100")),0);
            vessel.setPos(3.5,59.89,.5);l.addFreshEntity(vessel);
            // Keep observer player close enough for Console's 12-block crew assignment check, then move behind camera once underway!
            p.connection.teleport(6,63,-3,145,15);
            VehicleOwnership.get(p.server).registerPlaced(vessel.getUUID(),p.getUUID(),"naval:de_s100",l.getGameTime());
            VehicleOwnership.get(p.server).put(vessel.getUUID(),
                VehicleOwnership.get(p.server).entry(vessel.getUUID()).get().withOwner(VehicleOwnership.Kind.STATE,nation));

            trip=new Fleet.Trip();trip.actor=p.getUUID();trip.body=trip.vehicle=vessel.getUUID();
            trip.name="Kiel S-100";trip.dim=l.dimension().location().toString();
            trip.stops.add(new Fleet.Stop(new BlockPos(3,60,30),null,Fleet.Policy.PASS));
            Fleet.get(p.server).trips.put(trip.vehicle,trip);

            recruit=enlist(l,military,citizen,"Heinrich",4.0,61.0,1.0);
            gunner=enlist(l,military,gunnerCitizen,"Friedrich",4.0,61.0,-3.0);

            // Submarine Type VIIC in adjacent deep lane
            uboat=NavalRegistry.VESSEL.get().create(l);uboat.setup(HullSpec.get(NavalTest.hull("de_uboot_viic")),0);
            uboat.setPos(-5.5,59.89,.5);l.addFreshEntity(uboat);
            VehicleOwnership.get(p.server).registerPlaced(uboat.getUUID(),p.getUUID(),"naval:de_uboot_viic",l.getGameTime());
            VehicleOwnership.get(p.server).put(uboat.getUUID(),
                VehicleOwnership.get(p.server).entry(uboat.getUUID()).get().withOwner(VehicleOwnership.Kind.STATE,nation));
            subTrip=new Fleet.Trip();subTrip.actor=p.getUUID();subTrip.body=subTrip.vehicle=uboat.getUUID();
            subTrip.name="U-96";subTrip.dim=l.dimension().location().toString();
            subTrip.stops.add(new Fleet.Stop(new BlockPos(-5,60,26),null,Fleet.Policy.PASS));
            Fleet.get(p.server).trips.put(subTrip.vehicle,subTrip);
            subCaptain=enlist(l,military,subCitizen,"Karl",-5.0,61.5,1.0);
        }
        if(t==35){
            var w=WorldRegistry.get(p.server);
            // Make p Nation leader so canManage(STATE) and canCommandMilitary(nation) hold when in nation
            put(w,"nations",nation,new Nation(nation,"Nordsee",city));
            military.nation(nation).commanders.add(p.getUUID());
            // Temporarily switch vehicle to private for unauthorized commander check: stranger town without military authority
            VehicleOwnership.get(p.server).put(vessel.getUUID(),
                VehicleOwnership.get(p.server).entry(vessel.getUUID()).get().withOwner(VehicleOwnership.Kind.PRIVATE,p.getUUID()));
            military.nation(nation).commanders.remove(p.getUUID());
            put(w,"playerTowns",p.getUUID(),UUID.randomUUID());
            check(command(p,trip,vessel,"assign",0,""+recruit.getId()).equals("denied")&&trip.crew.isEmpty(),"recruit rejected without authority");

            put(w,"playerTowns",p.getUUID(),city);
            military.nation(nation).commanders.add(p.getUUID());
            var r1=command(p,trip,vessel,"assign",0,""+recruit.getId());
            var r2=command(p,trip,vessel,"assign",2,""+gunner.getId()); // aft Flak gunner station
            check(r1.isEmpty()&&r2.isEmpty()&&trip.crew.size()==2,"recruit helm and gunner accepted by commander",r1,r2);
            if(!r1.isEmpty())return true;
            command(p,trip,vessel,"board",0,"");

            // Also assign & board U-boat commander
            VehicleOwnership.get(p.server).put(uboat.getUUID(),
                VehicleOwnership.get(p.server).entry(uboat.getUUID()).get().withOwner(VehicleOwnership.Kind.PRIVATE,p.getUUID()));
            p.connection.teleport(-3,63,0,145,15);
            var r3=command(p,subTrip,uboat,"assign",0,""+subCaptain.getId());
            check(r3.isEmpty()&&subTrip.crew.size()==1,"submarine recruit accepted by commander",r3);
            command(p,subTrip,uboat,"board",0,"");
            p.connection.teleport(6,63,-3,145,15);
        }
        if(t==72){
            check(recruit.getVehicle()==vessel&&gunner.getVehicle()==vessel&&trip.mode==Fleet.Mode.IDLE,"recruits at helm and aft flak",trip.mode,trip.warning);
            check(subCaptain.getVehicle()==uboat&&subTrip.mode==Fleet.Mode.IDLE,"submarine recruit at helm",subTrip.mode,subTrip.warning);
            command(p,trip,vessel,"start",0,"");
            command(p,subTrip,uboat,"start",0,"");
            uboat.setDepthOrder(2.2f);
            // Move observer player completely behind the camera so only the ships and actual Recruits crew render!
            p.connection.teleport(18,70,-18,145,15);
        }
        if(t%40==0)log("RECRUIT {} {} {} {} {} uboat {} depth {}",t,trip.mode,trip.warning,vessel.position(),vessel.speed(),uboat.position(),uboat.depth());
        if(trip.runs==1 && soldier.status==MilitaryData.Status.ACTIVE){
            check(clientHelmVerified,"client helm rider inside bridge without roof clipping");
            check(vessel.getZ()>26&&military.activeSoldiers(nation)==3&&military.soldierByEntity(recruit.getUUID())==soldier
                &&PopulationMilitary.citizensOf(p.server,List.of(city)).size()==3&&trip.crew.get(0).citizen().equals(citizen),
                "recruit naval transit and identity",vessel.position());
            check(uboat.getZ()>10&&uboat.depth()>.8f&&uboat.oxygen()>.5f,"submarine recruit crew transit and dive",uboat.position(),uboat.depth());
            trip.stops.add(new Fleet.Stop(new BlockPos(3,60,0),null,Fleet.Policy.PASS));
            command(p,trip,vessel,"move",0,"");
            soldier.status=MilitaryData.Status.DISCHARGED;
        }
        if(trip.mode==Fleet.Mode.PAUSED||t>650){
            check(soldier.status==MilitaryData.Status.DISCHARGED&&trip.warning.equals("denied")&&trip.runs==1,
                "recruit command revoked",trip.mode,trip.warning);
            return true;
        }
        return false;
    }
}
