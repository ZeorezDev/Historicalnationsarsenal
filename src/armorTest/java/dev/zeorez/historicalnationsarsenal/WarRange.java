package dev.zeorez.historicalnationsarsenal;

import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnations.war.*;
import dev.zeorez.historicalnations.war.WarModels.*;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.compat.mts.TankMount;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import java.util.UUID;

/** Only compiled in disposable Gradle test runs. Synthetic HNC settlements deliberately outside the range. */
final class WarRange {
    static WarRecord war;
    static EntityVehicleF_Physics target;
    static dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound practice;
    static UUID found(WorldRegistry w,UUID player,int index) throws Exception {
        var ctor=Geography.Founding.class.getDeclaredConstructor(int.class,String.class);
        ctor.setAccessible(true);
        var town=UUID.randomUUID();
        w.createTownWithTerritory(town,player,ctor.newInstance(index,"City"+index),
                new Territory.Location(Level.OVERWORLD.location(),index,0),new Territory(town,player,index));
        return w.createNation(player,"Nation"+index).id();
    }
    static void tick(ServerPlayer p,int t) {
        try {
            var s=p.server;
            var level=p.serverLevel();
            var w=WorldRegistry.get(s);
            if(t==2) {
                var a=found(w,p.getUUID(),47);
                var b=found(w,UUID.randomUUID(),48);
                w.wars.setRuntimeEnabled(true);
                dev.zeorez.historicalnations.TerritoryConfig.WAR_ENABLED.set(true);
                WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_OPEN);
                war=new WarRecord(UUID.randomUUID(),a,b,false,System.currentTimeMillis(),0,WarState.ACTIVE);
                w.wars.addWar(war);
                for(var v:mcinterface1201.WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class))
                    if(v.position.z<0 && TankMount.supports(v))target=v;
                var owners=VehicleOwnership.get(s);
                owners.put(target.uniqueUUID,owners.entry(target.uniqueUUID).orElseThrow().withOwner(VehicleOwnership.Kind.STATE,b));
                RangeTest.check("HNC permitted in unclaimed area",HncBridge.combatArea(level,p.blockPosition(),a));
                RangeTest.check("HNC territory denied",!HncBridge.combatArea(level,new BlockPos(47*16,-60,0),a));
                RangeTest.check("active enemy",HncBridge.activeEnemies(s,a,b));
                war.state=WarState.PAUSED;
                RangeTest.check("paused enemy rejected",!HncBridge.activeEnemies(s,a,b));
                war.state=WarState.ACTIVE;
                WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_CLOSED);
                // A closed war window turns the gunner's shot into practice fire, never into live fire.
                RangeTest.check("closed window: practice only",!TankMount.liveFire(p,RangeTest.tank) && TankMount.operator(p,RangeTest.tank.uniqueUUID));
                WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_OPEN);
            }
            if(t==55) {
                for(int x=-10;x<=10;x++)for(int y=-60;y<-49;y++)
                    level.setBlockAndUpdate(new BlockPos(x,y,-18),net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
            }
            // Both tanks face the same way, so the round strikes the target's rear plate: gun damage x 1.25 after penetration.
            double expected=TankMount.spec(RangeTest.tank).damage()*1.25;
            if(t==140) RangeTest.check("rear penetration on hostile "+TankMount.spec(target).id()+", damage="+target.damageVar.currentValue,
                    Math.abs(target.damageVar.currentValue-expected)<1e-6);
            // Practice round (no nation, as TankMount fires outside war) straight into the same hostile tank: no damage at all.
            if(t==150) {
                WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_CLOSED);
                var from=new net.minecraft.world.phys.Vec3(target.position.x,target.position.y+1.4,target.position.z+7);
                practice=dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound.create(p,RangeTest.tank.uniqueUUID,null,from,
                        new net.minecraft.world.phys.Vec3(0,0,-1),new dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound.Gun(false,
                        TankMount.spec(RangeTest.tank).penetration(),TankMount.spec(RangeTest.tank).damage(),from),1);
                level.addFreshEntity(practice);
            }
            if(t==175) {
                RangeTest.check("practice round hit and did no damage, damage="+target.damageVar.currentValue,
                        practice!=null && practice.isRemoved() && Math.abs(target.damageVar.currentValue-expected)<1e-6);
                WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_OPEN);
            }
        } catch(Exception ex) { HistoricalNationsArsenal.LOGGER.error("[range] FAIL war fixture",ex); }
    }
}
