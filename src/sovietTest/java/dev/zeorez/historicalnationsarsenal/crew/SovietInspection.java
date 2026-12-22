package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.compat.mts.TankMount;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.WrapperEntity;
import mcinterface1201.WrapperWorld;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.mcinterface.InterfaceManager;
import net.minecraft.world.level.GameType;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

/** Disposable, reloaded gallery only. Uses the real seat, rack, operator and trigger APIs. */
@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID)
public final class SovietInspection {
    private static int t;
    private static final List<EntityVehicleF_Physics> fleet=new ArrayList<>();
    private static PartSeat gunner;
    private static EntityInventoryContainer rack;

    /** Names whoever takes the test player off a seat before the round was fired. */
    @SubscribeEvent
    public static void mount(net.minecraftforge.event.entity.EntityMountEvent e) {
        if(!Boolean.getBoolean("hna.inspectSoviet") || e.getLevel().isClientSide || !(e.getEntityMounting() instanceof net.minecraft.server.level.ServerPlayer))return;
        int phase=(t-90)%17;
        if(e.isDismounting() && phase<14) LOGGER.info("[inspection] early dismount phase {} by {}",phase,
                StackWalker.getInstance().walk(f->f.skip(4).limit(14).map(x->x.getClassName().replaceAll(".*\\.","")+"."+x.getMethodName()+":"+x.getLineNumber()).toList()));
    }

    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent event) {
        if(!Boolean.getBoolean("hna.inspectSoviet") || event.phase!=TickEvent.Phase.END) return;
        var server=event.getServer();
        var players=server.getPlayerList().getPlayers();
        if(players.isEmpty())return;
        var p=players.get(0);
        if(++t==80){
            p.setGameMode(GameType.CREATIVE);
            for(var v:WrapperWorld.getWrapperFor(p.serverLevel()).getEntitiesOfType(EntityVehicleF_Physics.class)){
                if(TankMount.supports(v)&&v.definition.packID.equals("hna_su"))fleet.add(v);
            }
            fleet.sort(Comparator.comparing(v->v.definition.systemName));
            LOGGER.info("[inspection] restored {} distinct {}",fleet.size(),fleet.stream().map(v->v.uniqueUUID).distinct().count());
        }
        if(t<90 || (t-90)/17>=fleet.size())return;
        var v=fleet.get((t-90)/17);
        String id=v.definition.systemName;
        var owners=VehicleOwnership.get(server);
        var spec=TankMount.spec(v);
        int phase=(t-90)%17;
        if(phase==0){
            gunner=null;
            rack=null;
            p.connection.teleport(v.position.x+3,v.position.y+.2,v.position.z,0,0);
            var adapter=new Road(null,v);
            var roles=adapter.roles();
            var def=ContentRegistry.catalog().get(id).orElseThrow();
            boolean ok=roles.size()==def.gameplay().getInt("seats",-1) && adapter.military()
                    && roles.get(0).equals("driver") && roles.contains("gunner")==(spec.gunner()!=null)
                    && roles.contains("commander")==(spec.commander()!=null) && roles.contains("loader")==(spec.loader()!=null)
                    && owners.entry(v.uniqueUUID).filter(e->e.owner().equals(p.getUUID())).isPresent();
            for(Object o:v.allParts){
                if(o instanceof PartSeat s && TankMount.gunner(s))gunner=s;
                if(o instanceof PartInteractable store && store.inventory!=null)rack=store.inventory;
            }
            LOGGER.info("[inspection] {} {} roles={} pos={} rack={}",id,ok?"OK":"FAIL",roles,v.position,rack!=null);
        }
        if(gunner==null || rack==null)return;
        if(phase==3){
            String ammo=spec.shellRound()?"su_tank_shell":"su_rifle_ammo";
            rack.setStack(InterfaceManager.coreInterface.getStackForProperties("historical_nations_arsenal:"+ammo,0,2),0);
            if(!gunner.setRider(WrapperEntity.getWrapperFor(p),true))LOGGER.warn("[inspection] {} mount FAIL",id);
        }
        if(phase==7){
            var old=owners.entry(v.uniqueUUID).orElse(null);
            if(old==null)return;
            try {
                owners.put(v.uniqueUUID,old.withOwner(VehicleOwnership.Kind.PRIVATE,UUID.randomUUID()));
                TankMount.request(p,false);
                if(rack.getStack(0).getSize()!=2)LOGGER.warn("[inspection] {} permission FAIL",id);
            } finally {owners.put(v.uniqueUUID,old);}
        }
        if(phase==10 || phase==11){
            TankMount.request(p,false);
            LOGGER.info("[inspection] {} {} {}",id,phase==10?"fire":"cooldown",rack.getStack(0).getSize()==1?"OK":"FAIL");
            if(rack.getStack(0).getSize()!=1)LOGGER.info("[inspection] {} why= vehicle {} seat rider {} muzzle blocked by {}",id,p.getVehicle(),gunner.rider,p.serverLevel().getEntities(p,p.getBoundingBox().inflate(9),e->e.isPickable()).stream().map(Object::toString).limit(6).toList());
        }
        if(phase==14 && gunner.rider!=null)gunner.removeRider();
    }
}
