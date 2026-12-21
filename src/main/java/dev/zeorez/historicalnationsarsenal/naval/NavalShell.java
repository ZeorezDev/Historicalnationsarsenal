package dev.zeorez.historicalnationsarsenal.naval;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.ForgeEventFactory;

import java.util.UUID;

/**
 * A fictional naval shell: a visible ballistic projectile with abstract gameplay values. It ignores the vessel that
 * fired it, hits other hulls through their collision boxes, splashes on water and bursts on land. Blasts never break
 * blocks and go through Forge's explosion events, so claim and protection mods (and HNC) can veto them.
 */
public class NavalShell extends Projectile {
    private static final EntityDataAccessor<Byte> KIND = SynchedEntityData.defineId(NavalShell.class, EntityDataSerializers.BYTE);
    public static java.util.function.Consumer<NavalShell> clientTick = null;
    private UUID firedFrom;
    private int life;

    public NavalShell(EntityType<? extends NavalShell> type, Level level) {
        super(type, level);
        noCulling = true;
    }

    public static NavalShell fire(ServerLevel level, NavalVessel from, LivingEntity gunner, NavalGunnery.Kind kind, Vec3 pos, Vec3 dir) {
        NavalShell s = new NavalShell(NavalRegistry.SHELL.get(), level);
        s.entityData.set(KIND, (byte) kind.ordinal());
        s.setOwner(gunner);
        s.firedFrom = from.getUUID();
        s.setPos(pos.x, pos.y, pos.z);
        Vec3 v = dir.normalize().scale(kind.speed);
        s.setDeltaMovement(v);
        s.setYRot((float) Math.toDegrees(Math.atan2(-v.x, v.z)));
        s.setXRot((float) -Math.toDegrees(Math.atan2(v.y, v.horizontalDistance())));
        s.yRotO = s.getYRot();
        s.xRotO = s.getXRot();
        level.addFreshEntity(s);
        return s;
    }

    @Override protected void defineSynchedData() { entityData.define(KIND, (byte) 0); }

    public NavalGunnery.Kind kind() {
        int k = entityData.get(KIND);
        NavalGunnery.Kind[] all = NavalGunnery.Kind.values();
        return all[Math.max(0, Math.min(all.length - 1, k))];
    }

    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 512 * 512; }

    @Override public void tick() {
        super.tick();
        NavalGunnery.Kind k = kind();
        Vec3 from = position(), v = getDeltaMovement(), to = from.add(v);
        if (!level().isClientSide) {
            if (++life > 400 || getY() < level().getMinBuildHeight() - 16) { discard(); return; }
            HitResult hit = findHit(from, to);
            if (hit != null) { impact(hit, v); return; }
        } else if (clientTick != null) {
            clientTick.accept(this);
        }
        setPos(to.x, to.y, to.z);
        setDeltaMovement(v.x * .998, v.y - k.gravity, v.z * .998);
        yRotO = getYRot();
        xRotO = getXRot();
        setYRot((float) Math.toDegrees(Math.atan2(-v.x, v.z)));
        setXRot((float) -Math.toDegrees(Math.atan2(v.y, v.horizontalDistance())));
    }

    private HitResult findHit(Vec3 from, Vec3 to) {
        HitResult best = null;
        double bestD = Double.MAX_VALUE;
        BlockHitResult block = level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, this));
        if (block.getType() != HitResult.Type.MISS) { best = block; bestD = block.getLocation().distanceToSqr(from); }
        EntityHitResult ent = ProjectileUtil.getEntityHitResult(level(), this, from, to, getBoundingBox().expandTowards(getDeltaMovement()).inflate(1),
                e -> e.isPickable() && !e.isSpectator() && e != getOwner() && !(e instanceof NavalVessel) && !(e instanceof NavalShell)
                        && !(e.getVehicle() instanceof NavalVessel nv && nv.getUUID().equals(firedFrom)));
        if (ent != null && ent.getLocation().distanceToSqr(from) < bestD) { best = ent; bestD = ent.getLocation().distanceToSqr(from); }
        // hulls: march the segment through every nearby vessel's collision boxes
        double len = to.distanceTo(from);
        int steps = Math.max(1, (int) Math.ceil(len / .4));
        AABB seg = new AABB(from, to).inflate(1);
        for (NavalVessel nv : DeckPhysics.vessels(level())) {
            if (nv.isRemoved() || nv.spec() == null || nv.getUUID().equals(firedFrom) || !nv.getBoundingBox().intersects(seg)) continue;
            VesselPose p = nv.pose();
            for (int i = 1; i <= steps; i++) {
                Vec3 at = from.lerp(to, i / (double) steps);
                double d = at.distanceToSqr(from);
                if (d >= bestD) break;
                Vec3 l = p.toFrame(at.x, at.y, at.z);
                boolean in = false;
                for (HullSpec.Box b : nv.spec().solids()) if (b.contains(l.x, l.y, l.z)) { in = true; break; }
                if (in) { best = new VesselHit(at, nv); bestD = d; break; }
            }
        }
        return best;
    }

    /** A shell striking a vessel's hull. */
    static final class VesselHit extends HitResult {
        final NavalVessel vessel;
        VesselHit(Vec3 at, NavalVessel v) { super(at); vessel = v; }
        @Override public Type getType() { return Type.ENTITY; }
    }

    private void impact(HitResult hit, Vec3 v) {
        ServerLevel level = (ServerLevel) level();
        NavalGunnery.Kind k = kind();
        Vec3 at = hit.getLocation();
        UUID shooter = getOwner() == null ? null : getOwner().getUUID();
        byte type;
        if (hit instanceof BlockHitResult bh && level.getFluidState(bh.getBlockPos()).is(FluidTags.WATER)) {
            type = NavalPackets.FxImpact.WATER;
            // find the real surface so the column stands on the water, not inside it
            BlockPos.MutableBlockPos p = bh.getBlockPos().mutable();
            while (level.getFluidState(p.above()).is(FluidTags.WATER) && p.getY() < level.getMaxBuildHeight()) p.move(0, 1, 0);
            at = new Vec3(at.x, p.getY() + level.getFluidState(p).getHeight(level, p), at.z);
            // a near miss still shakes a hull right beside the splash
            for (NavalVessel nv : DeckPhysics.vessels(level)) {
                if (nv.isRemoved() || nv.spec() == null || nv.getUUID().equals(firedFrom)) continue;
                Vec3 l = nv.pose().toFrame(at.x, at.y, at.z);
                if (Math.abs(l.x) < nv.spec().beam() / 2 + 1.2 && Math.abs(l.z) < nv.spec().length() / 2 + 1 && NavalGunnery.mayDamage(level, shooter, nv))
                    nv.damageHull((float) (k.hull * .15 * NavalConfig.server(NavalConfig.GUN_HULL_DAMAGE, 1)));
            }
        } else if (hit instanceof VesselHit vh) {
            type = NavalPackets.FxImpact.HULL;
            if (NavalGunnery.mayDamage(level, shooter, vh.vessel))
                vh.vessel.damageHull((float) (k.hull * NavalConfig.server(NavalConfig.GUN_HULL_DAMAGE, 1)));
            blast(level, at, k);
        } else {
            type = NavalPackets.FxImpact.LAND;
            blast(level, at, k);
        }
        NavalPackets.FxImpact.send(level, at, type, k, v);
        discard();
    }

    private void blast(ServerLevel level, Vec3 at, NavalGunnery.Kind k) {
        if (!NavalConfig.server(NavalConfig.GUN_EXPLOSIONS, true)) return;
        UUID shooter = getOwner() == null ? null : getOwner().getUUID();
        if (!NavalGunnery.mayBlast(level, shooter, BlockPos.containing(at))) return;
        float power = (float) Math.min(4.0, k.blast * NavalConfig.server(NavalConfig.GUN_BLAST, 1));
        if (power <= 0) return;
        // damage only: blocks are never broken and nothing is set alight; Forge events let protection mods veto it
        Explosion ex = new Explosion(level, this, null, null, at.x, at.y, at.z, power, false, Explosion.BlockInteraction.KEEP);
        if (ForgeEventFactory.onExplosionStart(level, ex)) return;
        ex.explode();
        ex.clearToBlow();
    }

    @Override protected void onHit(HitResult hit) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Kind", entityData.get(KIND));
        if (firedFrom != null) tag.putUUID("FiredFrom", firedFrom);
        tag.putInt("Life", life);
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(KIND, tag.getByte("Kind"));
        if (tag.hasUUID("FiredFrom")) firedFrom = tag.getUUID("FiredFrom");
        life = tag.getInt("Life");
    }

    @Override public boolean isPickable() { return false; }
    @Override public boolean ignoreExplosion() { return true; }
    @Override public boolean isAttackable() { return false; }
    public static boolean isShell(Entity e) { return e instanceof NavalShell; }
}
