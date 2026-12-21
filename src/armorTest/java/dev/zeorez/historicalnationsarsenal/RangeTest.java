package dev.zeorez.historicalnationsarsenal;

import dev.zeorez.historicalnationsarsenal.compat.mts.TankMount;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.*;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.mcinterface.InterfaceManager;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID)
public class RangeTest {
    static EntityVehicleF_Physics tank;
    static PartSeat gun;
    static EntityInventoryContainer rack;
    static ArmourRound round;
    static int time,wait;
    static void check(String action,boolean pass) {
        LOGGER.info("[range] {} {}",pass?"PASS":"FAIL",action);
    }
    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent event) {
        if (!Boolean.getBoolean("hna.armorTest") || event.phase!=TickEvent.Phase.END) return;
        var players=event.getServer().getPlayerList().getPlayers();
        if (players.size()<Integer.getInteger("hna.crewCount",1)) return;
        if (++wait==1 && players.size()>=2) {
            players.get(0).teleportTo(3,-60,8);
            players.get(1).teleportTo(-7,-60,3);
            players.get(1).connection.teleport(-7,-60,3,-56,0);
        }
        if (wait<78) return;
        var p=players.get(0);
        var level=p.serverLevel();
        if (tank==null) {
            for (var v:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class))
                if (v.position.z>0 && TankMount.supports(v) && v.ticksExisted>10 && VehicleOwnership.get(p.server).entry(v.uniqueUUID).isPresent()) tank=v;
            if (tank==null) return;
        }
        int t=++time;
        if (t==1) {
            for(Object o:tank.allParts) {
                if (o instanceof PartSeat seat && TankMount.gunner(seat)) gun=seat;
                if (o instanceof PartInteractable store && store.inventory!=null) rack=store.inventory;
            }
            check("live MTS gunner and rack",gun!=null && rack!=null);
            if (gun==null || rack==null) return;
            for(int x=-10;x<=10;x++) for(int y=-60;y<-49;y++) level.setBlockAndUpdate(new BlockPos(x,y,-18),Blocks.STONE.defaultBlockState());
            // Main ammunition follows the gun: shells, or rifle rounds for a machine-gun armament (Panzer I).
            var spec=TankMount.spec(tank);
            rack.setStack(InterfaceManager.coreInterface.getStackForProperties("historical_nations_arsenal:"+(spec.shellRound()?"de_tank_shell":"de_rifle_ammo"),0,2),0);
            if (spec.shellRound()) rack.setStack(InterfaceManager.coreInterface.getStackForProperties("historical_nations_arsenal:de_rifle_ammo",0,1),1);
            TankMount.request(p,false);
            check("on foot denied",rack.getStack(0).getSize()==2);
            check("mount",gun.setRider(WrapperEntity.getWrapperFor(p),true));
            check("thin box at high speed",ArmourRound.intercept(new AABB(4,0,0,4.01,1,1),new Vec3(0,.5,.5),new Vec3(12,.5,.5))!=null);
        }
        if (gun==null || rack==null) return;
        if (net.minecraftforge.fml.ModList.get().isLoaded("historical_nations")) WarRange.tick(p,t);
        if (t==9) {
            var owners=VehicleOwnership.get(p.server);
            var old=owners.entry(tank.uniqueUUID).orElseThrow();
            owners.put(tank.uniqueUUID,old.withOwner(VehicleOwnership.Kind.PRIVATE,UUID.randomUUID()));
            TankMount.request(p,false);
            owners.put(tank.uniqueUUID,old);
            check("unauthorized gunner denied",rack.getStack(0).getSize()==2);
        }
        if (t==24 || t==25 || t==42 || t==50 || t==116 || t==204) {
            LOGGER.info("[range] t={} seat={} aim={} origin={} rack={}/{}",t,p.getVehicle(),gun.riderRelativeOrientation.angles,tank.position,rack.getStack(0).getSize(),rack.getStack(1).getSize());
            TankMount.request(p,t==42 || t==50);
            if(t==24 || t==25)check(t==24?"consume one":"reject during reload",rack.getStack(0).getSize()==1);
            if(t==42 || t==50){
                if (TankMount.spec(tank).coaxX()!=null) check("secondary limited",rack.getStack(1).isEmpty());
                else check("no secondary weapon, main rack untouched",rack.getStack(0).getSize()==1);
            }
            if(t==116)check("reload then fire",rack.getStack(0).isEmpty());
            if(t==204)check("empty, no spawn",level.getEntitiesOfClass(ArmourRound.class,p.getBoundingBox().inflate(100)).isEmpty());
        }
        if (t>=24 && t<=40) {
            if (round==null) round=level.getEntitiesOfClass(ArmourRound.class,p.getBoundingBox().inflate(100)).stream().findFirst().orElse(null);
            if(round!=null) LOGGER.info("[range] t={} xyz={} velocity={} removed={}",t,round.position(),round.getDeltaMovement(),round.isRemoved());
            if(t==40)check("swept wall impact",round!=null && round.isRemoved() && Math.abs(round.getZ()+17)<.001);
        }
        if(t==210 && gun.rider!=null)gun.removeRider();
        if(t==230 && players.size()>=2)event.getServer().halt(false);
    }
}
