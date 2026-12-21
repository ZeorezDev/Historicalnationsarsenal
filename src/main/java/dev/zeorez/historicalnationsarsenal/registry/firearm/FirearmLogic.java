package dev.zeorez.historicalnationsarsenal.registry.firearm;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.GameplayValues;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;
import dev.zeorez.historicalnationsarsenal.registry.entity.ExplosiveProjectile;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.*;

/**
 * Server-side firing and reloading, shared by every firearm. Shots are resolved from the shooter's
 * server-side position and view, never from client data. Damage uses the {@code firearm} damage type with
 * the shooter as attacker, so every protection that listens for attacks (HNC parcels and arenas, OPaC
 * claims, vanilla PvP and teams, Recruits ownership) applies. Blocks are never damaged.
 *
 * <p>The shooter is any {@link LivingEntity}, so the Recruits integration (0.4.0) reuses this class.
 */
public final class FirearmLogic {
    private FirearmLogic() {}

    public static final ResourceKey<DamageType> FIREARM_DAMAGE =
            ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(HistoricalNationsArsenal.MODID, "firearm"));

    /** Fires one shot if the weapon is ready. Returns true when a shot was fired. */
    public static boolean tryFire(LivingEntity shooter, InteractionHand hand, ItemStack stack, FirearmItem item) {
        return tryFire(shooter, hand, stack, item, null);
    }

    /**
     * Fires at {@code aim} when given (soldiers aim at their target instead of using their head rotation) and with the
     * soldier spread multiplier applied to non-player shooters.
     */
    public static boolean tryFire(LivingEntity shooter, InteractionHand hand, ItemStack stack, FirearmItem item, @javax.annotation.Nullable Vec3 aim) {
        if (!(shooter.level() instanceof ServerLevel level) || !HnaConfig.FIREARMS_ENABLED.get()) return false;
        GameplayValues g = item.values();
        long now = level.getGameTime();
        boolean singleUse = g.getBoolean("single_use", false);
        if (!singleUse) {
            if (FirearmStack.reloading(stack) || FirearmStack.ammo(stack) <= 0) return false;
            if (now - FirearmStack.lastShot(stack) < Math.max(1, g.getInt("interval", 20))) return false;
        } else if (shooter instanceof Player p && p.getCooldowns().isOnCooldown(item)) return false;

        if (item.type().equals("launcher")) {
            ExplosiveProjectile rocket = ExplosiveProjectile.rocket(level, shooter, (float) g.getDouble("power", 2.0));
            rocket.setItem(stack.copyWithCount(1));
            if (aim != null) {
                Vec3 d = aim.subtract(shooter.getEyePosition());
                rocket.shoot(d.x, d.y, d.z, (float) g.getDouble("velocity", 1.6), 1.5f);
            } else rocket.shootFromRotation(shooter, shooter.getXRot(), shooter.getYRot(), 0f, (float) g.getDouble("velocity", 1.6), 0.5f);
            level.addFreshEntity(rocket);
        } else {
            int pellets = Math.max(1, g.getInt("pellets", 1));
            for (int i = 0; i < pellets; i++) hitscan(level, shooter, g, aim);
        }

        Vec3 muzzle = shooter.getEyePosition().add(shooter.getViewVector(1f).scale(1.2)).add(0, -0.15, 0);
        level.sendParticles(ParticleTypes.SMOKE, muzzle.x, muzzle.y, muzzle.z, 3, 0.05, 0.05, 0.05, 0.01);
        level.sendParticles(ParticleTypes.SMALL_FLAME, muzzle.x, muzzle.y, muzzle.z, 1, 0.02, 0.02, 0.02, 0.0);
        HnaSounds.get(g.getString("sound", "shot.rifle")).ifPresent(s ->
                level.playSound(null, shooter.getX(), shooter.getY(), shooter.getZ(), s, SoundSource.PLAYERS,
                        (float) g.getDouble("volume", 3.0), 0.92f + level.random.nextFloat() * 0.16f));
        level.gameEvent(shooter, GameEvent.PROJECTILE_SHOOT, shooter.position());

        if (singleUse) {
            if (shooter instanceof Player p) {
                p.getCooldowns().addCooldown(item, Math.max(10, g.getInt("interval", 40)));
                if (!p.getAbilities().instabuild) stack.shrink(1);
            } else stack.shrink(1);
            return true;
        }
        FirearmStack.setAmmo(stack, FirearmStack.ammo(stack) - 1);
        FirearmStack.setLastShot(stack, now);
        stack.hurtAndBreak(1, shooter, e -> e.broadcastBreakEvent(hand));
        return true;
    }

    private static void hitscan(ServerLevel level, LivingEntity shooter, GameplayValues g, @javax.annotation.Nullable Vec3 aim) {
        double range = g.getDouble("range", 64) * HnaConfig.FIREARM_RANGE_MULTIPLIER.get();
        double spreadDeg = shooter.isCrouching() ? g.getDouble("aim_spread", 0.5) : g.getDouble("spread", 2.0);
        if (shooter.isSprinting()) spreadDeg *= 2;
        if (!(shooter instanceof Player)) spreadDeg *= HnaConfig.RECRUIT_SPREAD_MULTIPLIER.get();
        float baseYaw = shooter.getYRot(), basePitch = shooter.getXRot();
        if (aim != null) {
            Vec3 d = aim.subtract(shooter.getEyePosition());
            baseYaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90f;
            basePitch = (float) (-(Mth.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z)) * Mth.RAD_TO_DEG));
        }
        float yaw = baseYaw + (float) ((level.random.nextDouble() - 0.5) * 2 * spreadDeg);
        float pitch = basePitch + (float) ((level.random.nextDouble() - 0.5) * 2 * spreadDeg);
        Vec3 dir = Vec3.directionFromRotation(pitch, yaw);
        Vec3 eye = shooter.getEyePosition();
        Vec3 end = eye.add(dir.scale(range));

        BlockHitResult blockHit = level.clip(new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter));
        if (blockHit.getType() != HitResult.Type.MISS) end = blockHit.getLocation();

        EntityHitResult entityHit = ProjectileUtil.getEntityHitResult(level, shooter, eye, end,
                new AABB(eye, end).inflate(1.0),
                e -> e != shooter && !e.isSpectator() && e.isPickable() && !shooter.isPassengerOfSameVehicle(e) && mayHit(shooter, e));
        if (g.getBoolean("trail", false)) {
            double length = eye.distanceTo(entityHit == null ? end : entityHit.getLocation());
            for (double step = 2; step < Math.min(length, 26); step += 4) {
                Vec3 point = eye.add(dir.scale(step));
                level.sendParticles(ParticleTypes.END_ROD, point.x, point.y, point.z, 1, 0, 0, 0, 0);
            }
        }
        if (entityHit != null) {
            Entity target = entityHit.getEntity();
            double dist = eye.distanceTo(entityHit.getLocation());
            double falloffStart = range * g.getDouble("falloff_start", 0.5);
            double factor = dist <= falloffStart ? 1.0 : Mth.clampedLerp(1.0, g.getDouble("falloff_min", 0.5), (dist - falloffStart) / Math.max(1, range - falloffStart));
            float damage = (float) (g.getDouble("damage", 6) * factor * HnaConfig.FIREARM_DAMAGE_MULTIPLIER.get());
            DamageSource src = new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(FIREARM_DAMAGE), shooter);
            if (damage > 0 && target.hurt(src, damage) && target instanceof LivingEntity living) {
                // Rapid fire would otherwise be swallowed by vanilla's post-hit immunity frames.
                living.invulnerableTime = Math.min(living.invulnerableTime, g.getInt("target_immunity", 0));
            }
            Vec3 hit = entityHit.getLocation();
            level.sendParticles(ParticleTypes.CRIT, hit.x, hit.y, hit.z, 4, 0.1, 0.1, 0.1, 0.1);
        } else if (blockHit.getType() == HitResult.Type.BLOCK) {
            Vec3 hit = blockHit.getLocation();
            var state = level.getBlockState(blockHit.getBlockPos());
            if (!state.isAir())
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), hit.x, hit.y, hit.z, 6, 0.05, 0.05, 0.05, 0.1);
            level.sendParticles(ParticleTypes.SMOKE, hit.x, hit.y, hit.z, 1, 0, 0, 0, 0);
        }
    }

    /**
     * Soldiers' shots pass through anyone their own targeting may not attack (comrades, allies, the owner, anyone
     * HNC diplomacy protects). Players' shots are filtered by the normal attack events instead.
     */
    private static boolean mayHit(LivingEntity shooter, Entity e) {
        if (shooter instanceof Player || !(shooter instanceof net.minecraft.world.entity.Mob mob) || !(e instanceof LivingEntity living)) return true;
        return mob.canAttack(living);
    }

    /** Fired with an empty magazine: click, then start a reload if ammunition is available. */
    public static void empty(ServerPlayer sp, ItemStack stack, FirearmItem item) {
        long now = sp.level().getGameTime();
        if (now - FirearmStack.lastShot(stack) >= 10) {
            HnaSounds.get("empty").ifPresent(s -> sp.level().playSound(null, sp.getX(), sp.getY(), sp.getZ(), s, SoundSource.PLAYERS, 0.6f, 1f));
            FirearmStack.setLastShot(stack, now - Math.max(1, item.values().getInt("interval", 20)) + 10);
        }
        startReload(sp, stack, item);
    }

    /** Begins a reload (key press or empty trigger). Validated entirely on the server. */
    public static boolean startReload(ServerPlayer sp, ItemStack stack, FirearmItem item) {
        if (!item.usesMagazine() || FirearmStack.reloading(stack)) return false;
        if (FirearmStack.ammo(stack) >= item.magazine()) return false;
        if (!infinite(sp) && countAmmo(sp, item) <= 0) {
            sp.displayClientMessage(Component.translatable("hna.weapon.no_ammo").withStyle(ChatFormatting.RED), true);
            return false;
        }
        sp.stopUsingItem();
        FirearmStack.startReload(stack, sp.level().getGameTime(), Math.max(5, item.values().getInt("reload_ticks", 40)));
        HnaSounds.get(item.values().getString("reload_sound", "reload.magazine")).ifPresent(s ->
                sp.level().playSound(null, sp.getX(), sp.getY(), sp.getZ(), s, SoundSource.PLAYERS, 0.8f, 1f));
        return true;
    }

    static void finishReload(ServerPlayer sp, ItemStack stack, FirearmItem item) {
        int need = item.magazine() - FirearmStack.ammo(stack);
        int got = infinite(sp) ? need : takeAmmo(sp, item, need);
        FirearmStack.setAmmo(stack, FirearmStack.ammo(stack) + got);
        FirearmStack.clearReload(stack);
    }

    private static boolean infinite(ServerPlayer sp) {
        return sp.getAbilities().instabuild && HnaConfig.CREATIVE_INFINITE_AMMO.get();
    }

    public static Item ammoItem(FirearmItem item) {
        var r = HnaItems.all().get(item.values().getString("ammo", ""));
        return r == null || !r.isPresent() ? null : r.get();
    }

    public static int countAmmo(Player p, FirearmItem item) {
        Item ammo = ammoItem(item);
        if (ammo == null) return 0;
        int n = 0;
        for (ItemStack s : p.getInventory().items) if (s.is(ammo)) n += s.getCount();
        if (p.getOffhandItem().is(ammo)) n += p.getOffhandItem().getCount();
        return n;
    }

    private static int takeAmmo(Player p, FirearmItem item, int need) {
        Item ammo = ammoItem(item);
        if (ammo == null) return 0;
        int got = 0;
        var inv = p.getInventory();
        for (int i = 0; i < inv.getContainerSize() && got < need; i++) {
            ItemStack s = inv.getItem(i);
            if (!s.is(ammo)) continue;
            int take = Math.min(need - got, s.getCount());
            s.shrink(take);
            got += take;
        }
        return got;
    }
}
