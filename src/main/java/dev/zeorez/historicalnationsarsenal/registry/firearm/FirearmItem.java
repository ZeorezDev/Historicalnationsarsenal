package dev.zeorez.historicalnationsarsenal.registry.firearm;

import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.content.GameplayValues;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;
import dev.zeorez.historicalnationsarsenal.registry.entity.ExplosiveProjectile;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

/**
 * The one shared implementation for every weapon definition. All values are abstract gameplay numbers
 * read from the definition (and server overrides); they are not real-world specifications.
 *
 * <p>Gameplay keys: {@code type} (rifle, pistol, smg, mg, assault, launcher, grenade), {@code ammo}
 * (content ID of the ammunition item), {@code magazine}, {@code damage}, {@code range}, {@code interval}
 * (ticks between shots), {@code automatic}, {@code reload_ticks}, {@code spread} and {@code aim_spread}
 * (degrees), {@code recoil} (degrees, camera only), {@code zoom} (FOV factor while sneaking),
 * {@code durability}, {@code sound}, {@code reload_sound}, {@code power} (explosives), {@code fuse} (grenades).
 *
 * <p>Right click fires (hold for automatic weapons); the reload key, or firing an empty weapon, reloads
 * from fictional ammunition in the inventory. Everything happens on the server.
 */
public final class FirearmItem extends Item implements HistoricalItem {
    private final ContentDefinition definition;

    public FirearmItem(ContentDefinition def) {
        super(properties(def));
        this.definition = def;
    }

    private static Properties properties(ContentDefinition def) {
        String type = def.gameplay().getString("type", "rifle");
        Properties p = new Properties();
        if (type.equals("grenade") || def.gameplay().getBoolean("single_use", false)) return p.stacksTo(def.gameplay().getInt("stack", 4));
        return p.durability(Math.max(1, def.gameplay().getInt("durability", 500)));
    }

    @Override public ContentDefinition definition() { return definition; }
    public GameplayValues values() { return ContentRegistry.gameplay(definition); }
    public String type() { return values().getString("type", "rifle").toLowerCase(Locale.ROOT); }
    public boolean twoHanded() { return values().getBoolean("two_handed", !type().equals("pistol") && !type().equals("grenade")); }
    public boolean usesMagazine() { return !type().equals("grenade") && !values().getBoolean("single_use", false); }
    public int magazine() { return Math.max(1, values().getInt("magazine", 5)); }

    @Override public int getMaxDamage(ItemStack stack) { return usesMagazine() ? Math.max(1, values().getInt("durability", 500)) : 0; }

    @Override public UseAnim getUseAnimation(ItemStack stack) { return UseAnim.NONE; }
    @Override public int getUseDuration(ItemStack stack) { return 72000; }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide) return InteractionResultHolder.consume(stack);
        ServerPlayer sp = (ServerPlayer) player;
        if (!HnaConfig.FIREARMS_ENABLED.get()) {
            sp.displayClientMessage(Component.translatable("hna.weapon.disabled").withStyle(ChatFormatting.RED), true);
            return InteractionResultHolder.fail(stack);
        }
        switch (type()) {
            case "grenade" -> { throwGrenade(sp, stack); return InteractionResultHolder.consume(stack); }
            default -> {
                if (!values().getBoolean("single_use", false)) {
                    if (FirearmStack.reloading(stack)) return InteractionResultHolder.fail(stack);
                    if (FirearmStack.ammo(stack) <= 0) { FirearmLogic.empty(sp, stack, this); return InteractionResultHolder.fail(stack); }
                }
                FirearmLogic.tryFire(sp, hand, stack, this);
                if (values().getBoolean("automatic", false)) player.startUsingItem(hand);
                return InteractionResultHolder.consume(stack);
            }
        }
    }

    @Override
    public void onUseTick(Level level, LivingEntity entity, ItemStack stack, int remaining) {
        if (level.isClientSide || !(entity instanceof ServerPlayer sp) || !values().getBoolean("automatic", false)) return;
        if (FirearmStack.reloading(stack)) { sp.stopUsingItem(); return; }
        if (FirearmStack.ammo(stack) <= 0) { sp.stopUsingItem(); FirearmLogic.empty(sp, stack, this); return; }
        FirearmLogic.tryFire(sp, sp.getUsedItemHand(), stack, this);
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
        if (level.isClientSide || !usesMagazine() || !FirearmStack.reloading(stack)) return;
        if (!(entity instanceof ServerPlayer sp)) return;
        boolean held = sp.getMainHandItem() == stack || sp.getOffhandItem() == stack;
        if (!held) { FirearmStack.clearReload(stack); return; }
        if (level.getGameTime() >= FirearmStack.reloadEnd(stack)) FirearmLogic.finishReload(sp, stack, this);
    }

    private void throwGrenade(ServerPlayer sp, ItemStack stack) {
        if (sp.getCooldowns().isOnCooldown(this)) return;
        GameplayValues g = values();
        ExplosiveProjectile p = ExplosiveProjectile.grenade(sp.level(), sp, g.getInt("fuse", 60), (float) g.getDouble("power", 1.5));
        p.setItem(stack.copyWithCount(1));
        p.shootFromRotation(sp, sp.getXRot(), sp.getYRot(), -10f, (float) g.getDouble("velocity", 1.0), 1.0f);
        sp.level().addFreshEntity(p);
        HnaSounds.get("grenade.throw").ifPresent(s -> sp.level().playSound(null, sp.getX(), sp.getY(), sp.getZ(), s, SoundSource.PLAYERS, 0.8f, 1.0f));
        sp.getCooldowns().addCooldown(this, Math.max(10, g.getInt("interval", 30)));
        if (!sp.getAbilities().instabuild) stack.shrink(1);
    }

    /** Animation state changes on every shot; only a different item should replay the equip animation. */
    @Override
    public boolean shouldCauseReequipAnimation(ItemStack oldStack, ItemStack newStack, boolean slotChanged) {
        return slotChanged || oldStack.getItem() != newStack.getItem();
    }

    @Override
    public boolean isBarVisible(ItemStack stack) { return usesMagazine() || super.isBarVisible(stack); }

    @Override
    public int getBarWidth(ItemStack stack) {
        if (!usesMagazine()) return super.getBarWidth(stack);
        return Math.round(13f * FirearmStack.ammo(stack) / magazine());
    }

    @Override
    public int getBarColor(ItemStack stack) { return usesMagazine() ? 0xC8B06A : super.getBarColor(stack); }

    @Override
    public void appendHoverText(ItemStack stack, Level level, List<Component> tooltip, TooltipFlag flag) {
        if (usesMagazine()) {
            tooltip.add(Component.translatable("hna.weapon.ammo", FirearmStack.ammo(stack), magazine()).withStyle(ChatFormatting.GOLD));
            String ammo = values().getString("ammo", "");
            var ammoItem = HnaItems.all().get(ammo);
            if (ammoItem != null && ammoItem.isPresent())
                tooltip.add(Component.translatable("hna.weapon.uses", ammoItem.get().getDescription()).withStyle(ChatFormatting.GRAY));
        }
        HistoricalItem.appendHistoricalTooltip(definition, tooltip);
    }

    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(dev.zeorez.historicalnationsarsenal.client.item.ClientItems.firearm(this));
    }
}
