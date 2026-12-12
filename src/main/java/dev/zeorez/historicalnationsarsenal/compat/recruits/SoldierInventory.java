package dev.zeorez.historicalnationsarsenal.compat.recruits;

import com.talhanation.recruits.entities.AbstractRecruitEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.function.Predicate;

/** Reads and takes items from a soldier's own backpack slots (never from its worn equipment). */
final class SoldierInventory {
    private SoldierInventory() {}

    static int count(AbstractRecruitEntity r, Item item) {
        var inv = r.getInventory();
        int n = 0;
        for (int i = RecruitsHooks.FIRST_STORAGE_SLOT; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.is(item)) n += s.getCount();
        }
        return n;
    }

    static int take(AbstractRecruitEntity r, Item item, int want) {
        var inv = r.getInventory();
        int got = 0;
        for (int i = RecruitsHooks.FIRST_STORAGE_SLOT; i < inv.getContainerSize() && got < want; i++) {
            ItemStack s = inv.getItem(i);
            if (!s.is(item)) continue;
            int t = Math.min(want - got, s.getCount());
            s.shrink(t);
            got += t;
        }
        if (got > 0) inv.setChanged();
        return got;
    }

    static ItemStack find(AbstractRecruitEntity r, Predicate<ItemStack> p) {
        var inv = r.getInventory();
        for (int i = RecruitsHooks.FIRST_STORAGE_SLOT; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (!s.isEmpty() && p.test(s)) return s;
        }
        return ItemStack.EMPTY;
    }
}
