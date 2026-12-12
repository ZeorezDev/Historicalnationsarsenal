package dev.zeorez.historicalnationsarsenal.registry.entity;

import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Fictional gameplay explosive. A grenade has a fuse and bounces; a launcher warhead flies straight and
 * bursts on impact. Explosions never break blocks (ExplosionInteraction.NONE) and are attributed to the
 * thrower, so HNC, OPaC and the server's PvP rules decide whether anyone may be hurt.
 */
public class ExplosiveProjectile extends ThrowableItemProjectile {
    private int fuse = -1;          // ticks until detonation, -1 = detonate on impact
    private float power = 1.5f;
    private boolean rocket;

    public ExplosiveProjectile(EntityType<? extends ExplosiveProjectile> type, Level level) { super(type, level); }

    public static ExplosiveProjectile grenade(Level level, LivingEntity owner, int fuseTicks, float power) {
        ExplosiveProjectile p = new ExplosiveProjectile(HnaEntities.EXPLOSIVE.get(), level);
        p.setOwner(owner);
        p.setPos(owner.getX(), owner.getEyeY() - 0.1, owner.getZ());
        p.fuse = fuseTicks;
        p.power = power;
        return p;
    }

    public static ExplosiveProjectile rocket(Level level, LivingEntity owner, float power) {
        ExplosiveProjectile p = grenade(level, owner, 100, power);
        p.rocket = true;
        p.setNoGravity(true);
        return p;
    }

    @Override protected Item getDefaultItem() { return Items.IRON_NUGGET; }

    @Override protected float getGravity() { return rocket ? 0.0f : 0.04f; }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            if (rocket || tickCount % 3 == 0)
                level().addParticle(rocket ? ParticleTypes.LARGE_SMOKE : ParticleTypes.SMOKE, getX(), getY(), getZ(), 0, 0.02, 0);
            return;
        }
        if (fuse >= 0 && --fuse <= 0) detonate();
    }

    @Override
    protected void onHitEntity(EntityHitResult hit) {
        if (rocket) detonate();
        else setDeltaMovement(getDeltaMovement().scale(-0.2));
    }

    @Override
    protected void onHitBlock(BlockHitResult hit) {
        super.onHitBlock(hit);
        if (rocket) { detonate(); return; }
        // Grenades bounce off the face they hit and lose most of their speed.
        Vec3 v = getDeltaMovement();
        Vec3 n = Vec3.atLowerCornerOf(hit.getDirection().getNormal());
        Vec3 r = v.subtract(n.scale(2 * v.dot(n))).scale(0.35);
        setDeltaMovement(r);
        setPos(hit.getLocation().add(n.scale(0.05)));
    }

    @Override protected void onHit(HitResult hit) {
        if (hit.getType() == HitResult.Type.ENTITY) onHitEntity((EntityHitResult) hit);
        else if (hit.getType() == HitResult.Type.BLOCK) onHitBlock((BlockHitResult) hit);
    }

    private void detonate() {
        if (level().isClientSide || isRemoved()) return;
        if (HnaConfig.EXPLOSIVES_ENABLED.get()) {
            float p = (float) Math.min(power * HnaConfig.EXPLOSIVE_POWER_MULTIPLIER.get(), 4.0);
            level().explode(this, getX(), getY(), getZ(), p, Level.ExplosionInteraction.NONE);
        }
        discard();
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Fuse", fuse); tag.putFloat("Power", power); tag.putBoolean("Rocket", rocket);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        fuse = tag.getInt("Fuse"); power = tag.getFloat("Power"); rocket = tag.getBoolean("Rocket");
        setNoGravity(rocket);
    }
}
