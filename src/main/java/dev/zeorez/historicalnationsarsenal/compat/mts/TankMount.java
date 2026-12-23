package dev.zeorez.historicalnationsarsenal.compat.mts;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.network.*;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import dev.zeorez.historicalnationsarsenal.vehicle.TankSpecs;
import net.minecraft.ChatFormatting;
import mcinterface1201.*;
import minecrafttransportsimulator.baseclasses.*;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.mcinterface.InterfaceManager;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.*;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.network.PacketDistributor;
import java.util.*;

/** Server-only bridge. Never use client-mutable MTS animation variables as authoritative weapon state. */
public final class TankMount implements ArmourRound.Platform {
    private static final Map<EntityVehicleF_Physics,State> states=new WeakHashMap<>();
    private static final Map<ServerPlayer,Integer> requests=new WeakHashMap<>();
    private static final TankMount INSTANCE=new TankMount();

    static void install() {
        ArmourRound.platform=INSTANCE;
        MinecraftForge.EVENT_BUS.addListener(TankMount::tick);
        MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent e)->{ states.clear(); requests.clear(); });
    }

    public static TankSpecs.Spec spec(EntityVehicleF_Physics v) {
        if (v==null || v.definition==null || !("hna_de".equals(v.definition.packID) && v.definition.systemName.startsWith("de_")
                || "hna_su".equals(v.definition.packID) && v.definition.systemName.startsWith("su_"))) return null;
        return TankSpecs.get(v.definition.systemName);
    }

    public static boolean supports(EntityVehicleF_Physics v) { return spec(v)!=null; }

    private static boolean seatIs(PartSeat seat,TankSpecs.Seat role) {
        var p=seat.placementDefinition.pos;
        return role!=null && role.at(p.x,p.z);
    }

    public static boolean gunner(PartSeat seat) {
        var spec=spec(seat.vehicleOn);
        return spec!=null && seatIs(seat,spec.gunner());
    }

    public static boolean commander(PartSeat seat) {
        var spec=spec(seat.vehicleOn);
        return spec!=null && seatIs(seat,spec.commander());
    }

    private static class State {
        float yaw,pitch;
        int reload,total,mg;
        boolean hatch;
        void send(ServerLevel level, EntityVehicleF_Physics v, boolean fired) {
            var p=v.position;
            var packet=new TurretPacket(v.uniqueUUID,yaw,pitch,reload,total,mg,hatch,fired);
            HnaNetwork.CHANNEL.send(PacketDistributor.NEAR.with(()->new PacketDistributor.TargetPoint(
                    p.x,p.y,p.z,160,level.dimension())),packet);
        }
    }

    private static ServerPlayer occupant(ServerLevel level,PartSeat seat) {
        if (seat.rider==null) return null;
        var p=level.getServer().getPlayerList().getPlayer(seat.rider.getID());
        return p!=null && p.level()==level && p.getVehicle() instanceof BuilderEntityLinkedSeat b && b.entity==seat ? p:null;
    }

    private static void tick(TickEvent.LevelTickEvent event) {
        if (event.phase!=TickEvent.Phase.END || !(event.level instanceof ServerLevel level)) return;
        for (var v:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class)) {
            var spec=spec(v);
            if (!v.isValid || spec==null) continue;
            State state=states.computeIfAbsent(v,unused->new State());
            float yaw=state.yaw, pitch=state.pitch;
            boolean hatch=state.hatch;
            state.hatch=false;
            ServerPlayer gunner=null;
            for (Object o:v.allParts) if (o instanceof PartSeat seat && seat.rider!=null) {
                ServerPlayer user=occupant(level,seat);
                if (user==null) continue;
                if (seatIs(seat,spec.commander())) state.hatch=true;
                if (!gunner(seat) || !permitted(user,v.uniqueUUID)) continue;
                gunner=user;
                var aim=seat.riderRelativeOrientation.angles;
                if (Double.isFinite(aim.x) && Double.isFinite(aim.y)) {
                    if (spec.limit()>=180) state.yaw=Mth.wrapDegrees(Mth.approachDegrees(yaw,(float)aim.y,spec.traverse()));
                    else state.yaw=Mth.approach(yaw,Mth.clamp(Mth.wrapDegrees((float)aim.y),-spec.limit(),spec.limit()),spec.traverse());
                    state.pitch=Mth.approach(pitch,Mth.clamp((float)aim.x,spec.elevationUp(),spec.elevationDown()),.85f);
                }
            }
            boolean moved=yaw!=state.yaw || pitch!=state.pitch;
            if (moved && !"hna_su".equals(v.definition.packID) && level.getGameTime()%10==0) sound(level,vec(v.position),SoundEvents.PISTON_EXTEND,.22f,.58f);
            if (state.mg>0) state.mg--;
            if (state.reload>0 && --state.reload==0) {
                if (!"hna_su".equals(v.definition.packID)) sound(level,vec(v.position),SoundEvents.IRON_TRAPDOOR_CLOSE,.85f,.72f);
                if (gunner!=null) tell(gunner,"ready");
            }
            if ((moved || hatch!=state.hatch || level.getGameTime()%40==0) && (gunner!=null || hatch || state.hatch || state.total>0 || state.yaw!=0 || state.pitch!=0))
                state.send(level,v,false);
        }
    }

    /** True when a shot from this gunner would be live HNC combat fire rather than harmless practice. */
    public static boolean liveFire(ServerPlayer p,EntityVehicleF_Physics v) {
        if (!permitted(p,v.uniqueUUID)) return false;
        if (!ModList.get().isLoaded(HncBridge.MODID)) return true;
        UUID nation=HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
        return HncBridge.combatArea(p.serverLevel(),p.blockPosition(),nation);
    }

    /** Owner or named driver of the vehicle: enough for practice fire. */
    public static boolean operator(ServerPlayer p,UUID source) {
        if (p.isSpectator() || !p.isAlive() || !HnaConfig.FIREARMS_ENABLED.get()) return false;
        var entry=VehicleOwnership.get(p.server).entry(source).orElse(null);
        return entry!=null && VehicleOwnership.canUse(p.server,entry,p.getUUID());
    }

    private static boolean permitted(ServerPlayer p,UUID source) {
        if (p.isSpectator() || !p.isAlive() || !HnaConfig.FIREARMS_ENABLED.get()) return false;
        var entry=VehicleOwnership.get(p.server).entry(source).orElse(null);
        if (entry==null || !VehicleOwnership.canUse(p.server,entry,p.getUUID())) return false;
        if (!ModList.get().isLoaded(HncBridge.MODID)) return true; // harmless standalone range only
        UUID nation=HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
        return nation!=null && VehicleOwnership.side(p.server,entry).filter(nation::equals).isPresent()
                && HncBridge.canCommandMilitary(p.server,nation,p.getUUID());
    }

    @Override public boolean authorized(ServerPlayer p,UUID source,UUID nation) {
        return permitted(p,source) && HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).filter(nation::equals).isPresent();
    }

    private static void tell(ServerPlayer p,String msg) {
        p.displayClientMessage(Component.translatable("hna.tank."+msg),true);
    }

    public record Bore(Vec3 start,Vec3 muzzle,Vec3 direction) {}
    private static Vec3 vec(Point3D p) { return new Vec3(p.x,p.y,p.z); }

    public static Bore bore(EntityVehicleF_Physics v,float yaw,float pitch,boolean light,double kick) {
        // Same ordered transforms as $hull > $turret > $cannon > $recoil in the generated MTS definition.
        var spec=spec(v);
        boolean coax=light && spec.coaxX()!=null;
        var turn=new RotationMatrix().rotateY(yaw);
        var elevation=new RotationMatrix().rotateX(pitch);
        var base=new Point3D(coax?spec.coaxX():0,0,spec.gunZ()-spec.turretZ()).rotate(turn)
                .add(spec.turretX(),spec.gunY()-spec.kick()*kick,spec.turretZ()).rotate(v.orientation).add(v.position);
        var dir=new Point3D(0,0,1).rotate(elevation).rotate(turn).rotate(v.orientation);
        return new Bore(vec(base),vec(base).add(vec(dir).scale(coax?spec.coaxLength():spec.muzzle())),vec(dir));
    }

    public static double recoil(int remaining,int total) {
        int age=total-remaining;
        return remaining<=0?0:Math.pow(Math.max(0,1-age/13.0),2);
    }

    public static void request(ServerPlayer p,boolean light) {
        Integer previous=requests.put(p,p.tickCount);
        if (previous!=null && previous==p.tickCount) return;
        if (!(p.getVehicle() instanceof BuilderEntityLinkedSeat b) || !(b.entity instanceof PartSeat seat)
                || !gunner(seat) || occupant(p.serverLevel(),seat)!=p) { tell(p,"denied"); return; }
        var v=seat.vehicleOn;
        var spec=spec(v);
        if (light && spec.coaxX()==null) { tell(p,"denied"); return; }
        var level=p.serverLevel();
        UUID nation=HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
        boolean live=ModList.get().isLoaded(HncBridge.MODID);
        // Outside HNC war conditions the vehicle's operators may still fire for practice: the round flies, hits and shows its
        // effects, but it carries no nation, so it never damages a vehicle, a living entity or a block.
        boolean combat=liveFire(p,v);
        boolean practice=!combat && operator(p,v.uniqueUUID);
        if (!v.isValid || v.outOfHealth || (!light && !HnaConfig.EXPLOSIVES_ENABLED.get()) || (!combat && !practice)) { tell(p,"denied"); return; }
        State state=states.computeIfAbsent(v,unused->new State());
        if ((light?state.mg:state.reload)>0) { tell(p,"busy"); return; }
        var bore=bore(v,state.yaw,state.pitch,light,recoil(state.reload,state.total));
        Vec3 pos=bore.muzzle();
        if (!level.hasChunkAt(BlockPos.containing(pos)) || (live && combat && !HncBridge.combatArea(level,BlockPos.containing(pos),nation))
                || ArmourRound.trace(level,p,v.uniqueUUID,bore.start(),pos,new ArmourRound.Gun(light,0,0,pos))!=null) { tell(p,"blocked"); return; }
        // A machine-gun main armament (Panzer I) fires rifle rounds with the tank's own gun values.
        boolean rifle=light || !spec.shellRound();
        var gun=light?new ArmourRound.Gun(true,6,2,pos):new ArmourRound.Gun(rifle,spec.penetration(),spec.damage(),pos);
        var shell=ArmourRound.create(p,v.uniqueUUID,practice?null:nation,pos,bore.direction(),gun,spec.speedScale());
        if (!consume(v,shell,level,rifle)) { tell(p,"empty"); return; }
        if (light) state.mg=4;
        else {
            int delay=Math.max(3,(int)Math.round(HnaConfig.RELOAD_TICKS.get()*spec.reloadScale()));
            for (Object o:v.allParts) if (o instanceof PartSeat s && seatIs(s,spec.loader())) {
                ServerPlayer loader=occupant(level,s);
                if (loader!=null && (practice?operator(loader,v.uniqueUUID):permitted(loader,v.uniqueUUID))) delay=delay*3/4;
            }
            state.reload=state.total=delay;
        }
        if (practice && live) tell(p,"practice");
        state.send(level,v,!rifle);
        // Lighter guns sound sharper and smaller; the scale comes from the gun's damage value.
        float size=(float)Math.min(1,spec.damage()/24);
        sound(level,pos,HnaSounds.get(rifle?"shot.mg":"shot.tank").orElse(SoundEvents.GENERIC_EXPLODE),rifle?1.5f:2f+4f*size,rifle?1f:1.35f-.35f*size);
        Vec3 d=bore.direction();
        for(int i=0;i<(rifle?1:Math.max(3,Math.round(7*size)));i++){
            Vec3 a=pos.add(d.scale(i*.115));
            level.sendParticles(ParticleTypes.FLAME,a.x,a.y,a.z,2,.038*i,.038*i,.038*i,.026);
            level.sendParticles(ParticleTypes.LARGE_SMOKE,a.x,a.y,a.z,2,.08,.08,.08,.066);
        }
        if (!rifle) level.sendParticles(ParticleTypes.POOF,v.position.x,v.position.y+.23,v.position.z,Math.round(28*size),1.68,.1,2.13,.06);
    }

    private static boolean consume(EntityVehicleF_Physics v,ArmourRound round,ServerLevel level,boolean light) {
        String id="historical_nations_arsenal:"+("hna_su".equals(v.definition.packID)?"su_":"de_")+(light?"rifle_ammo":"tank_shell");
        for (Object o:v.allParts) if (o instanceof PartInteractable part && part.inventory!=null) {
            var rack=part.inventory;
            for (int i=0;i<rack.getSize();i++) {
                var original=rack.getStack(i);
                if (original.isEmpty() || !id.equals(InterfaceManager.coreInterface.getStackItemName(original))) continue;
                var next=original.copy();
                next.split(1);
                rack.setStack(next,i);
                if (level.addFreshEntity(round)) return true;
                rack.setStack(original,i);
                return false;
            }
        }
        return false;
    }

    private static void sound(ServerLevel level,Vec3 pos,SoundEvent event,float volume,float pitch) {
        level.playSound(null,pos.x,pos.y,pos.z,event,SoundSource.PLAYERS,volume,pitch);
    }

    @Override public boolean crew(LivingEntity e,UUID source) {
        return e.getVehicle() instanceof BuilderEntityLinkedSeat b && b.entity instanceof PartSeat s
                && s.vehicleOn!=null && source.equals(s.vehicleOn.uniqueUUID);
    }

    @Override public ArmourRound.Contact trace(ServerLevel level,UUID source,Vec3 a,Vec3 b,ArmourRound.Gun gun) {
        boolean light=gun.light();
        ArmourRound.Contact result=null;
        for (var target:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class)) {
            if (!target.isValid || source.equals(target.uniqueUUID) || !bounds(target.encompassingBox).intersects(new AABB(a,b).inflate(.08))) continue;
            for (var box:target.collisionBoxes) {
                if (!box.collisionTypes.contains(minecrafttransportsimulator.jsondefs.JSONCollisionGroup.CollisionType.ATTACK)) continue;
                var pos=ArmourRound.intercept(bounds(box).inflate(.04),a,b);
                if (pos==null) continue;
                b=pos;
                var armour=spec(target);
                TankSpecs.Hit hit=null;
                if (armour!=null) {
                    var travel=b.subtract(a);
                    var local=new Point3D(travel.x,travel.y,travel.z).normalize().reOrigin(target.orientation);
                    hit=TankSpecs.resolve(armour,local.x,local.y,local.z,gun.penetration(),gun.damage(),pos.distanceTo(gun.origin()));
                }
                final TankSpecs.Hit outcome=hit;
                result=new ArmourRound.Contact(pos,true,p->{
                    var entry=VehicleOwnership.get(p.server).entry(target.uniqueUUID).orElse(null);
                    if (entry==null || target.outOfHealth || VehicleOwnership.canUse(p.server,entry,p.getUUID())) return;
                    UUID friendly=HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
                    UUID enemy=VehicleOwnership.side(p.server,entry).orElse(null);
                    if (!HncBridge.activeEnemies(p.server,friendly,enemy) || !HncBridge.combatArea(level,BlockPos.containing(vec(target.position)),friendly)) return;
                    double points=outcome!=null?(light && outcome.outcome()!=TankSpecs.Outcome.PENETRATION?0:outcome.damage()):(light?2:gun.damage()*1.5);
                    if (outcome!=null) p.displayClientMessage(Component.translatable("hna.tank.hit."+outcome.outcome().name().toLowerCase(java.util.Locale.ROOT),
                            Component.translatable("hna.tank.zone."+outcome.zone())).withStyle(outcome.outcome()==TankSpecs.Outcome.PENETRATION
                            ?ChatFormatting.GREEN:ChatFormatting.GOLD),true);
                    if (points>0) target.attack(new Damage(points,box,null,WrapperEntity.getWrapperFor(p),null));
                },outcome!=null && outcome.outcome()==TankSpecs.Outcome.RICOCHET);
            }
        }
        return result;
    }

    private static AABB bounds(BoundingBox b) {
        var c=b.globalCenter;
        return new AABB(c.x-b.widthRadius,c.y-b.heightRadius,c.z-b.depthRadius,c.x+b.widthRadius,c.y+b.heightRadius,c.z+b.depthRadius);
    }
}
