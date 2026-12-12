package dev.zeorez.historicalnationsarsenal.compat.recruits;

import com.talhanation.recruits.entities.AbstractRecruitEntity;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

/**
 * Keeps a soldier with a firearm from running at a target it can already shoot. Active only when the soldier is not
 * following, not moving to a commanded position, not mounting and close to any hold position, so every native
 * movement command still wins. Inside 5 blocks it steps aside and Recruits' melee goal takes over.
 */
final class RecruitFirearmStandGoal extends Goal {
    private final AbstractRecruitEntity soldier;

    RecruitFirearmStandGoal(AbstractRecruitEntity soldier) {
        this.soldier = soldier;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (!HnaConfig.RECRUIT_FIREARMS.get()) return false;
        if (!(soldier.getMainHandItem().getItem() instanceof FirearmItem item) || !RecruitFirearmGoal.usable(soldier.getMainHandItem())) return false;
        LivingEntity t = soldier.getTarget();
        if (t == null || !t.isAlive() || !soldier.getShouldRanged() || soldier.getState() == 3) return false;
        if (soldier.getShouldFollow() || soldier.getShouldMovePos() || soldier.getShouldMount() || soldier.needsToGetFood()) return false;
        if (soldier.getShouldHoldPos() && soldier.getHoldPos() != null && soldier.getHoldPos().distanceToSqr(soldier.position()) > 64) return false;
        double range = item.values().getDouble("range", 64) * HnaConfig.FIREARM_RANGE_MULTIPLIER.get();
        double d = soldier.distanceTo(t);
        return d > 5 && d < range * 0.9 && soldier.getSensing().hasLineOfSight(t);
    }

    @Override public boolean canContinueToUse() { return canUse(); }
    @Override public void start() { soldier.getNavigation().stop(); }
    @Override public void tick() { soldier.getNavigation().stop(); }
}
