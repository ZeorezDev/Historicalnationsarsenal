package dev.zeorez.historicalnationsarsenal.registry.entity;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.*;
import net.minecraftforge.entity.IEntityAdditionalSpawnData;
import net.minecraftforge.network.NetworkHooks;
import java.util.UUID;
import java.util.function.Consumer;

/** Short-lived, unsaved ammunition. Only the server resolves hits. Coordinates and time use blocks and ticks. */
public final class ArmourRound extends Entity implements IEntityAdditionalSpawnData {
    /** metal: armour was struck. ricochet: the round glanced off (sparks, no blast). */
    public record Contact(Vec3 point, boolean metal, Consumer<ServerPlayer> onHit, boolean ricochet) {
        public Contact(Vec3 point, boolean metal, Consumer<ServerPlayer> onHit) { this(point,metal,onHit,false); }
    }
    /** Fictional gun power carried by a round. origin is the muzzle, used for range falloff. */
    public record Gun(boolean light, double penetration, double damage, Vec3 origin) {}
    public interface Platform {
        Contact trace(ServerLevel level, UUID source, Vec3 from, Vec3 to, Gun gun);
        boolean crew(LivingEntity e, UUID source);
        boolean authorized(ServerPlayer user, UUID source, UUID nation);
    }
    public interface Armed { void trigger(ServerPlayer pilot); }
    public static Platform platform, aviation;
    private UUID source, shooter, nation;
    private double gravity, drag;
    private boolean light;
    private double penetration, damage;
    private Vec3 origin = Vec3.ZERO;
    public boolean light() { return light; }
    public Gun gun() { return new Gun(light,penetration,damage,origin); }

    public ArmourRound(EntityType<? extends ArmourRound> type, Level level) {
        super(type,level);
        noPhysics = true;
    }

    public static ArmourRound create(ServerPlayer player, UUID vehicle, UUID nation, Vec3 muzzle, Vec3 direction, boolean light) {
        return create(player,vehicle,nation,muzzle,direction,new Gun(light,light?6:120,light?2:24,muzzle),1);
    }

    public static ArmourRound create(ServerPlayer player, UUID vehicle, UUID nation, Vec3 muzzle, Vec3 direction, Gun gun, double speedScale) {
        boolean light = gun.light();
        ArmourRound p = new ArmourRound(HnaEntities.ROUND.get(),player.level());
        p.source = vehicle;
        p.shooter = player.getUUID();
        p.nation = nation;
        p.light = light;
        p.setPos(muzzle);
        p.gravity = HnaConfig.SHELL_GRAVITY.get() * (light ? .6 : 1);
        p.drag = HnaConfig.SHELL_DRAG.get() * (light ? 2 : 1);
        p.penetration = gun.penetration();
        p.damage = gun.damage();
        p.origin = muzzle;
        p.setDeltaMovement(direction.normalize().scale(HnaConfig.SHELL_SPEED.get() * (light ? .88 : speedScale)));
        return p;
    }

    public static Vec3 advance(Vec3 velocity, double gravity, double drag) {
        return velocity.scale(1 - drag).add(0,-gravity,0);
    }

    public static Vec3 intercept(AABB box, Vec3 a, Vec3 b) {
        return box.contains(a) ? a : box.clip(a,b).orElse(null);
    }

    public static Contact trace(ServerLevel level, Entity context, UUID source, Vec3 a, Vec3 b, Gun gun) {
        boolean light = gun.light();
        var block = level.clip(new ClipContext(a,b,ClipContext.Block.COLLIDER,ClipContext.Fluid.ANY,context));
        Contact best = block.getType()==HitResult.Type.MISS ? null : new Contact(block.getLocation(),false,p->{});
        Vec3 limit = best==null ? b : best.point;
        Contact vehicle = platform==null ? null : platform.trace(level,source,a,limit,gun);
        if (vehicle!=null) { best=vehicle; limit=best.point; }
        if (aviation!=null) {
            var plane=aviation.trace(level,source,a,limit,gun);
            if(plane!=null) {best=plane; limit=best.point;}
        }
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class,new AABB(a,limit).inflate(.1))) {
            if (!target.isAlive() || target.isSpectator() || target==context || platform!=null && platform.crew(target,source) || aviation!=null && aviation.crew(target,source)) continue;
            Vec3 hit=intercept(target.getBoundingBox().inflate(.04),a,limit);
            if (hit==null) continue;
            limit=hit;
            best=new Contact(hit,false,p->{
                UUID friendly=HncBridge.playerNation(p.server,p.getUUID()).map(HncBridge.NationRef::id).orElse(null);
                UUID other=HncBridge.entityNation(target).orElse(null);
                if (HncBridge.activeEnemies(p.server,friendly,other) && HncBridge.combatArea(level,target.blockPosition(),friendly)
                        && (!(target instanceof net.minecraft.world.entity.player.Player victim) || p.canHarmPlayer(victim)))
                    target.hurt(level.damageSources().playerAttack(p),(float)((light?3:Math.min(20,4+gun.damage()*.42))*HnaConfig.FIREARM_DAMAGE_MULTIPLIER.get()));
            });
        }
        return best;
    }

    @Override public void tick() {
        super.tick();
        if (isRemoved()) return;
        Vec3 a=position(), v=getDeltaMovement(), b=a.add(v);
        if (level() instanceof ServerLevel level) {
            if ((platform==null && aviation==null) || tickCount>(light?36:96) || !level.hasChunksAt(BlockPos.containing(a),BlockPos.containing(b))
                    || !level.getWorldBorder().isWithinBounds(BlockPos.containing(b))) { discard(); return; }
            Contact contact=trace(level,this,source,a,b,gun());
            if (contact!=null) {
                Vec3 pos=contact.point;
                setPos(pos);
                var p=level.getServer().getPlayerList().getPlayer(shooter);
                Platform firing=level.getEntity(source) instanceof Armed ? aviation : platform;
                if (nation!=null && p!=null && p.level()==level && firing!=null && firing.authorized(p,source,nation)
                        && HncBridge.combatArea(level,blockPosition(),nation)) contact.onHit.accept(p);
                level.sendParticles(contact.metal?ParticleTypes.ELECTRIC_SPARK:ParticleTypes.POOF,
                        pos.x,pos.y,pos.z,light?3:18,.22,.18,.22,.09);
                if (contact.ricochet) {
                    level.sendParticles(ParticleTypes.CRIT,pos.x,pos.y,pos.z,14,.1,.1,.1,.6);
                    level.playSound(null,blockPosition(),SoundEvents.ANVIL_PLACE,SoundSource.PLAYERS,light?.4f:2.2f,1.8f);
                    discard();
                    return;
                }
                if (!light) {
                    level.sendParticles(ParticleTypes.EXPLOSION,pos.x,pos.y,pos.z,1,0,0,0,0);
                    level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,pos.x,pos.y,pos.z,8,.32,.14,.32,.03);
                }
                level.playSound(null,blockPosition(),contact.metal?SoundEvents.ANVIL_LAND:SoundEvents.GENERIC_EXPLODE,
                        SoundSource.PLAYERS,light?.5f:3f,contact.metal?1.35f:.83f);
                discard();
                return;
            }
        } else if (!light && tickCount%2==0) {
            level().addParticle(ParticleTypes.SMOKE,a.x,a.y,a.z,0,.005,0);
        } else if (light && HnaConfig.EFFECTS.get()>0) {
            level().addParticle(ParticleTypes.CRIT,a.x,a.y,a.z,0,0,0);
            if (tickCount%2==0 && HnaConfig.EFFECTS.get()>=2)
                level().addParticle(ParticleTypes.SMOKE,a.x,a.y,a.z,0,.002,0);
        }
        setPos(b);
        setDeltaMovement(advance(v,gravity,drag));
    }

    @Override public Packet<ClientGamePacketListener> getAddEntityPacket() { return NetworkHooks.getEntitySpawningPacket(this); }
    @Override public void writeSpawnData(FriendlyByteBuf b) {
        var v=getDeltaMovement();
        b.writeBoolean(light).writeDouble(gravity).writeDouble(drag).writeDouble(v.x).writeDouble(v.y).writeDouble(v.z);
    }
    @Override public void readSpawnData(FriendlyByteBuf b) {
        light=b.readBoolean(); gravity=b.readDouble(); drag=b.readDouble();
        setDeltaMovement(b.readDouble(),b.readDouble(),b.readDouble());
    }
    @Override protected void defineSynchedData() {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
}
