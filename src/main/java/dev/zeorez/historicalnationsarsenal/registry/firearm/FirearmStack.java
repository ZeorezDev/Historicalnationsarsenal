package dev.zeorez.historicalnationsarsenal.registry.firearm;

import net.minecraft.world.item.ItemStack;

/** The firearm state kept on the item stack. Synced to clients with the stack, which drives animations. */
public final class FirearmStack {
    private FirearmStack() {}

    private static final String AMMO = "HnaAmmo", LAST_SHOT = "HnaLastShot", RELOAD_START = "HnaReloadStart", RELOAD_END = "HnaReloadEnd";

    public static int ammo(ItemStack s) { return s.hasTag() ? s.getTag().getInt(AMMO) : 0; }
    public static void setAmmo(ItemStack s, int n) { s.getOrCreateTag().putInt(AMMO, Math.max(0, n)); }

    public static long lastShot(ItemStack s) { return s.hasTag() ? s.getTag().getLong(LAST_SHOT) : 0; }
    public static void setLastShot(ItemStack s, long t) { s.getOrCreateTag().putLong(LAST_SHOT, t); }

    public static long reloadStart(ItemStack s) { return s.hasTag() ? s.getTag().getLong(RELOAD_START) : 0; }
    public static long reloadEnd(ItemStack s) { return s.hasTag() ? s.getTag().getLong(RELOAD_END) : 0; }
    public static boolean reloading(ItemStack s) { return reloadEnd(s) > 0; }

    public static void startReload(ItemStack s, long now, int ticks) {
        s.getOrCreateTag().putLong(RELOAD_START, now);
        s.getOrCreateTag().putLong(RELOAD_END, now + ticks);
    }

    public static void clearReload(ItemStack s) {
        if (!s.hasTag()) return;
        s.getTag().remove(RELOAD_START);
        s.getTag().remove(RELOAD_END);
    }
}
