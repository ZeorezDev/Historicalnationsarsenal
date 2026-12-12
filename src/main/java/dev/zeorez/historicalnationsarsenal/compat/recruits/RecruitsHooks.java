package dev.zeorez.historicalnationsarsenal.compat.recruits;

import com.talhanation.recruits.entities.AbstractRecruitEntity;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.WrappedGoal;
import net.minecraft.world.item.ItemStack;

import java.util.Optional;
import java.util.UUID;

/** Direct Recruits calls. Only loaded through {@link RecruitsCompat} after Recruits has been detected. */
final class RecruitsHooks {
    private RecruitsHooks() {}

    /** Inventory slots 0-5 mirror head, chest, legs, feet, offhand, mainhand; the backpack starts at 6. */
    static final int FIRST_STORAGE_SLOT = 6;

    static boolean probe() {
        return AbstractRecruitEntity.class.getName() != null;
    }

    static void attach(Entity e) {
        if (!(e instanceof AbstractRecruitEntity r) || !isSoldier(r)) return;
        for (WrappedGoal g : r.goalSelector.getAvailableGoals())
            if (g.getGoal() instanceof RecruitFirearmGoal) return;   // already attached to this instance
        r.goalSelector.addGoal(0, new RecruitFirearmGoal(r));
        r.goalSelector.addGoal(1, new RecruitFirearmStandGoal(r));
        r.goalSelector.addGoal(5, new RecruitFieldCareGoal(r));
    }

    /** Recruits' combat units. Workers (Villager Workers extends the same base class) are left alone. */
    static boolean isSoldier(Entity e) {
        if (!(e instanceof AbstractRecruitEntity)) return false;
        String cls = e.getClass().getName();
        return cls.startsWith("com.talhanation.recruits.");
    }

    static Optional<UUID> owner(Entity e) {
        return e instanceof AbstractRecruitEntity r ? Optional.ofNullable(r.getOwnerUUID()) : Optional.empty();
    }

    static Optional<UUID> group(Entity e) {
        return e instanceof AbstractRecruitEntity r ? Optional.ofNullable(r.getGroup()) : Optional.empty();
    }

    static ItemStack equip(LivingEntity e, EquipmentSlot slot, ItemStack stack) {
        AbstractRecruitEntity r = (AbstractRecruitEntity) e;
        ItemStack old = r.getItemBySlot(slot).copy();
        r.setItemSlot(slot, stack);
        r.getInventory().setItem(r.getInventorySlotIndex(slot), stack);
        return old;
    }

    static int stored(LivingEntity e, net.minecraft.world.item.Item item) {
        return SoldierInventory.count((AbstractRecruitEntity) e, item);
    }

    static ItemStack store(LivingEntity e, ItemStack stack) {
        var inv = ((AbstractRecruitEntity) e).getInventory();
        ItemStack rest = stack.copy();
        for (int i = FIRST_STORAGE_SLOT; i < inv.getContainerSize() && !rest.isEmpty(); i++) {
            ItemStack s = inv.getItem(i);
            if (!s.isEmpty() && ItemStack.isSameItemSameTags(s, rest) && s.getCount() < s.getMaxStackSize()) {
                int move = Math.min(rest.getCount(), s.getMaxStackSize() - s.getCount());
                s.grow(move);
                rest.shrink(move);
            }
        }
        for (int i = FIRST_STORAGE_SLOT; i < inv.getContainerSize() && !rest.isEmpty(); i++) {
            if (inv.getItem(i).isEmpty()) { inv.setItem(i, rest.copy()); rest = ItemStack.EMPTY; }
        }
        inv.setChanged();
        return rest;
    }
}
