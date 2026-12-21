package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.registry.*;
import dev.zeorez.historicalnationsarsenal.registry.vehicle.AircraftKit;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.*;
import java.util.UUID;

final class AirCombat implements ArmourRound.Platform {
    static UUID nation(ServerPlayer p){
        return HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
    }
    static boolean operator(ServerPlayer p,Aviation.Storch plane){
        return p.isAlive() && !p.isSpectator() && plane.isAlive() && plane.frame().armed()
                && HnaConfig.FIREARMS_ENABLED.get() && plane.getControllingPassenger()==p
                && VehicleOwnership.get(p.server).entry(plane.getUUID())
                    .filter(e->VehicleOwnership.canUse(p.server,e,p.getUUID())).isPresent();
    }
    @Override public boolean authorized(ServerPlayer p,UUID source,UUID side){
        return side!=null && p.getVehicle() instanceof Aviation.Storch plane && plane.getUUID().equals(source)
                && operator(p,plane) && side.equals(nation(p))
                && VehicleOwnership.get(p.server).entry(source).flatMap(e->VehicleOwnership.side(p.server,e)).filter(side::equals).isPresent()
                && HncBridge.canCommandMilitary(p.server,side,p.getUUID())
                && HncBridge.combatArea(p.serverLevel(),p.blockPosition(),side)
                && HncBridge.combatArea(p.serverLevel(),plane.blockPosition(),side);
    }
    static boolean enemy(ServerPlayer p,Aviation.Storch plane){
        UUID side=nation(p);
        var entry=VehicleOwnership.get(p.server).entry(plane.getUUID()).orElse(null);
        return side!=null && entry!=null && !VehicleOwnership.canManage(p.server,entry,p.getUUID()) && !entry.drivers().contains(p.getUUID())
                && HncBridge.activeEnemies(p.server,side,VehicleOwnership.side(p.server,entry).orElse(null))
                && HncBridge.combatArea(p.serverLevel(),plane.blockPosition(),side)
                && HncBridge.combatArea(p.serverLevel(),p.blockPosition(),side);
    }
    static void fire(ServerPlayer p,Aviation.Storch plane){
        if(plane.reload()>0 || !operator(p,plane)) return;
        var level=p.serverLevel();
        var f=plane.frame();
        int slot=0;
        while(slot<plane.getContainerSize() && !plane.getItem(slot).is(HnaItems.all().get("de_rifle_ammo").get())) slot++;
        if(slot==plane.getContainerSize()){
            p.displayClientMessage(net.minecraft.network.chat.Component.translatable("hna.flight.empty"),true);
            return;
        }
        var values=ContentRegistry.gameplay(((AircraftKit)plane.asItem()).definition());
        var dir=Vec3.directionFromRotation(plane.getXRot(),plane.getYRot());
        var start=plane.position().add(new Vec3(0,f.y(),0).zRot((float)Math.toRadians(plane.getRoll()))
                .xRot((float)Math.toRadians(-plane.getXRot())).yRot((float)Math.toRadians(-plane.getYRot())));
        var pos=start.add(dir.scale(f.nose()+.4));
        UUID id=plane.getUUID(),side=nation(p);
        boolean live=ArmourRound.aviation.authorized(p,id,side);
        var gun=new ArmourRound.Gun(true,6,Math.max(1,Math.min(30,values.getInt("air_damage",3))),pos);
        if(!level.hasChunksAt(BlockPos.containing(start),BlockPos.containing(pos)) ||
                !level.getWorldBorder().isWithinBounds(BlockPos.containing(pos)) ||
                live && !HncBridge.combatArea(level,BlockPos.containing(pos),side) ||
                ArmourRound.trace(level,plane,id,start,pos,gun)!=null) return;
        if(!level.addFreshEntity(ArmourRound.create(p,id,live?side:null,pos,dir,gun,1))) return;
        plane.removeItem(slot,1);
        plane.syncAmmo();
        plane.reload(Math.max(3,Math.min(200,values.getInt("air_reload",5))));
        if(!live) p.displayClientMessage(net.minecraft.network.chat.Component.translatable("hna.flight.practice"),true);
        level.sendParticles(ParticleTypes.FLAME,pos.x,pos.y,pos.z,4,.05,.05,.05,.025);
        HnaSounds.get("shot.mg").ifPresent(sound->plane.playSound(sound,1.6f,1.13f));
    }
    @Override public boolean crew(LivingEntity e,UUID id){
        return e.getVehicle() instanceof Aviation.Storch plane && plane.getUUID().equals(id);
    }
    @Override public ArmourRound.Contact trace(ServerLevel level,UUID id,Vec3 a,Vec3 b,ArmourRound.Gun gun){
        ArmourRound.Contact best=null;
        for(var target:level.getEntitiesOfClass(Aviation.Storch.class,new AABB(a,b).inflate(30))){
            if(target.getUUID().equals(id) || !target.isAlive()) continue;
            for(var box:target.getShapes()){
                var hit=ArmourRound.intercept(box,a,b);
                if(hit==null) continue;
                b=hit;
                best=new ArmourRound.Contact(hit,true,p->{
                    if(enemy(p,target)) target.hurt(level.damageSources().generic(),(float)gun.damage());
                });
            }
        }
        return best;
    }
}
