package dev.zeorez.historicalnationsarsenal.compat.recruits;

import com.talhanation.recruits.entities.AbstractRecruitEntity;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmLogic;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmStack;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Lets an existing Recruits soldier use the HNA firearm in its hand: aim at the target Recruits' own targeting chose,
 * fire through the shared server path, reload from its backpack. It only acts when the soldier's native ranged toggle is
 * on and it is not passive, eating or mounting, and re-checks {@code canAttack} (where HNC's diplomacy decides) before
 * every shot. It sets no goal flags, so movement, formations and commands stay with Recruits' own goals.
 */
final class RecruitFirearmGoal extends Goal {
    private static final int PASSIVE = 3;
    private final AbstractRecruitEntity soldier;
    private int seeTime;
    private int burst;
    private long pauseUntil;

    RecruitFirearmGoal(AbstractRecruitEntity soldier) { this.soldier = soldier; }

    static boolean usable(ItemStack s) {
        return s.getItem() instanceof FirearmItem f && !f.type().equals("grenade");
    }

    @Override
    public boolean canUse() {
        if (!HnaConfig.RECRUIT_FIREARMS.get() || !HnaConfig.FIREARMS_ENABLED.get()) return false;
        LivingEntity target = soldier.getTarget();
        boolean fighting = target != null && target.isAlive() && soldier.getShouldRanged() && soldier.getState() != PASSIVE
                && !soldier.needsToGetFood() && !soldier.getShouldMount();
        if (fighting && !usable(soldier.getMainHandItem())) {
            soldier.switchMainHandItem(RecruitFirearmGoal::usable);
            return false;
        }
        if (!usable(soldier.getMainHandItem())) return false;
        return fighting || needsReload();
    }

    @Override public boolean canContinueToUse() { return canUse(); }
    @Override public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void stop() {
        seeTime = 0;
        burst = 0;
        soldier.setAggressive(false);
    }

    private boolean needsReload() {
        ItemStack s = soldier.getMainHandItem();
        if (!(s.getItem() instanceof FirearmItem f) || !f.usesMagazine()) return false;
        if (FirearmStack.reloading(s)) return true;
        var ammo = FirearmLogic.ammoItem(f);
        return FirearmStack.ammo(s) < f.magazine() && ammo != null && SoldierInventory.count(soldier, ammo) > 0;
    }

    @Override
    public void tick() {
        ItemStack stack = soldier.getMainHandItem();
        if (!(stack.getItem() instanceof FirearmItem item)) return;
        long now = soldier.level().getGameTime();

        if (item.usesMagazine()) {
            if (FirearmStack.reloading(stack)) {
                if (now >= FirearmStack.reloadEnd(stack)) finishReload(stack, item);
                return;
            }
            if (FirearmStack.ammo(stack) <= 0) { startReload(stack, item, now); return; }
        }

        LivingEntity target = soldier.getTarget();
        if (target == null || !target.isAlive() || !soldier.getShouldRanged() || soldier.getState() == PASSIVE) {
            soldier.setAggressive(false);
            if (item.usesMagazine() && FirearmStack.ammo(stack) < item.magazine()) startReload(stack, item, now);
            return;
        }
        double range = item.values().getDouble("range", 64) * HnaConfig.FIREARM_RANGE_MULTIPLIER.get();
        double dist = soldier.distanceTo(target);
        boolean canSee = soldier.getSensing().hasLineOfSight(target);
        soldier.getLookControl().setLookAt(target, 30f, 30f);
        if (!canSee || dist > range) { seeTime = 0; soldier.setAggressive(false); return; }
        soldier.setAggressive(true);
        if (++seeTime < 12 || now < pauseUntil) return;

        boolean single = item.values().getBoolean("single_use", false);
        if (single && dist < 8) return;                                         // launchers are not fired point-blank
        if (!soldier.canAttack(target)) return;                                  // HNC diplomacy and Recruits rules, re-checked per shot

        Vec3 aim = target.getBoundingBox().getCenter().add(0, target.getBbHeight() * 0.15, 0);
        if (FirearmLogic.tryFire(soldier, InteractionHand.MAIN_HAND, stack, item, aim)) {
            soldier.swing(InteractionHand.MAIN_HAND);
            if (item.values().getBoolean("automatic", false)) {
                if (++burst >= 4 + soldier.getRandom().nextInt(4)) { burst = 0; pauseUntil = now + 15 + soldier.getRandom().nextInt(15); }
            } else {
                pauseUntil = now + soldier.getRandom().nextInt(10);
            }
        }
    }

    private void startReload(ItemStack stack, FirearmItem item, long now) {
        var ammo = FirearmLogic.ammoItem(item);
        if (ammo == null || SoldierInventory.count(soldier, ammo) <= 0) return;
        int ticks = (int) Math.max(5, item.values().getInt("reload_ticks", 40) * HnaConfig.RECRUIT_RELOAD_MULTIPLIER.get());
        FirearmStack.startReload(stack, now, ticks);
        HnaSounds.get(item.values().getString("reload_sound", "reload.magazine")).ifPresent(s ->
                soldier.level().playSound(null, soldier.getX(), soldier.getY(), soldier.getZ(), s, SoundSource.HOSTILE, 0.8f, 1f));
    }

    private void finishReload(ItemStack stack, FirearmItem item) {
        var ammo = FirearmLogic.ammoItem(item);
        int need = item.magazine() - FirearmStack.ammo(stack);
        int got = ammo == null ? 0 : SoldierInventory.take(soldier, ammo, need);
        FirearmStack.setAmmo(stack, FirearmStack.ammo(stack) + got);
        FirearmStack.clearReload(stack);
    }
}
