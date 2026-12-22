package dev.zeorez.aviation;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnations.war.*;
import dev.zeorez.historicalnations.war.WarModels.*;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.registry.*;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.*;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.UUID;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

/** Opt-in dedicated fixture. Only use a disposable flat world. */
@Mod.EventBusSubscriber(modid=Aviation.ID)
public final class AirWarTest {
    static int ticks;
    static final String FIGHTER=System.getProperty("hna.airwar.fighter","de_bf109_e"),TARGET=System.getProperty("hna.airwar.target","de_ju52");
    static final UUID PILOT=UUID.fromString("81111111-1271-4f00-8888-010000001111");
    static UUID found(Object registry,UUID player,int index) throws Exception {
        WorldRegistry w=(WorldRegistry)registry;
        var ctor=Geography.Founding.class.getDeclaredConstructor(int.class,String.class);
        ctor.setAccessible(true);
        var town=UUID.randomUUID();
        w.createTownWithTerritory(town,player,ctor.newInstance(index,"City"+index),
                new Territory.Location(Level.OVERWORLD.location(),index,0),new Territory(town,player,index));
        return w.createNation(player,"Nation"+index).id();
    }
    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent event) {
        if(!Boolean.getBoolean("hna.airwar") || event.phase!=TickEvent.Phase.END || ++ticks!=60) return;
        try {
            var server=event.getServer();
            var level=server.overworld();
            level.getChunk(0,0);
            var owners=VehicleOwnership.get(server);
            var aircraft=level.getEntitiesOfClass(Aviation.Storch.class,new AABB(0,-63,0,16,-44,16));
            if(!aircraft.isEmpty()){
                var old=aircraft.stream().filter(v->v.frame().id().equals(FIGHTER)).findFirst().orElseThrow();
                FlightTest.check(owners.entry(old.getUUID()).filter(e->e.owner().equals(PILOT)).isPresent(),"pilot ownership after restart");
                FlightTest.check(old.getItem(4).getCount()==3,"stored ammunition after restart");
                return;
            }
            var p=FakePlayerFactory.get(level,new GameProfile(PILOT,"HnaPilot"));
            p.moveTo(6,-60,1);
            var w=WorldRegistry.get(server);
            var a=found(w,PILOT,47);
            var b=found(w,UUID.randomUUID(),48);
            w.wars.setRuntimeEnabled(true);
            dev.zeorez.historicalnations.TerritoryConfig.WAR_ENABLED.set(true);
            WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_OPEN);
            var war=new WarRecord(UUID.randomUUID(),a,b,false,System.currentTimeMillis(),0,WarState.ACTIVE);
            w.wars.addWar(war);
            var v=Aviation.PLANES.get(FIGHTER).get().create(level);
            var target=Aviation.PLANES.get(TARGET).get().create(level);
            v.moveTo(6,-60,1,0,0);
            level.getChunk(0,1);
            target.moveTo(6,-60,25,0,0);
            level.addFreshEntity(v);
            level.addFreshEntity(target);
            owners.registerPlaced(v.getUUID(),PILOT,v.frame().id(),0);
            owners.registerPlaced(target.getUUID(),PILOT,target.frame().id(),0);
            p.startRiding(v,true);
            v.setItem(4,new ItemStack(FlightTest.ammo(v.frame()),4));
            var guns=ArmourRound.aviation;
            FlightTest.check(guns.authorized(p,v.getUUID(),a),"HNC live fire");
            FlightTest.check(!AirCombat.enemy(p,target),"friendly plane protected");
            FlightTest.check(!HncBridge.combatArea(level,new BlockPos(47*16,-60,0),a),"claimed territory protected");
            owners.put(target.getUUID(),owners.entry(target.getUUID()).orElseThrow().withOwner(VehicleOwnership.Kind.STATE,b));
            FlightTest.check(AirCombat.enemy(p,target),"hostile aircraft");
            var from=new Vec3(6,-58,4);
            var hit=ArmourRound.trace(level,v,v.getUUID(),from,new Vec3(6,-58,27),new ArmourRound.Gun(true,6,3,from));
            FlightTest.check(hit!=null && hit.metal(),"airframe contact");
            float hp=target.getHealth();
            war.state=WarState.PAUSED;
            if(hit!=null)hit.onHit().accept(p);
            FlightTest.check(target.getHealth()==hp && !AirCombat.enemy(p,target),"war paused");
            war.state=WarState.ACTIVE;
            WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_CLOSED);
            FlightTest.check(!guns.authorized(p,v.getUUID(),a),"closed war window");
            var muzzle=new Vec3(6,-58.25,4.02);
            FlightTest.check(ArmourRound.trace(level,v,v.getUUID(),new Vec3(6,-58.25,1),muzzle,new ArmourRound.Gun(true,6,3,muzzle))==null,"muzzle clear");
            v.trigger(p);
            FlightTest.check(v.getItem(4).getCount()==3,"practice round consumed");
            WarSchedule.setOverrideMode(WarSchedule.OverrideMode.FORCE_OPEN);
            if(hit!=null)hit.onHit().accept(p);
            FlightTest.check(target.getHealth()<hp,"airframe damage");
            p.stopRiding();
            FlightTest.check(!guns.authorized(p,v.getUUID(),a),"dismounted trigger rejected");
        } catch(Exception e){LOGGER.error("[flight] FAIL air war fixture",e);}
    }
}
