package dev.zeorez.historicalnationsarsenal.registry.equipment;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.content.GameplayValues;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

/**
 * Shared implementation for non-weapon equipment. The definition's gameplay {@code function} selects
 * the behaviour: binoculars, canteen, medical_kit, ammunition, storage, field_telephone, toolkit or
 * passive. Values are abstract gameplay numbers.
 */
public class EquipmentItem extends Item implements HistoricalItem {
    protected final ContentDefinition definition;

    public EquipmentItem(ContentDefinition def) {
        super(properties(def));
        this.definition = def;
    }

    static Properties properties(ContentDefinition def) {
        GameplayValues g = def.gameplay();
        Properties p = new Properties();
        int durability = g.getInt("durability", 0);
        if (durability > 0) return p.durability(durability);
        return p.stacksTo(Math.max(1, Math.min(64, g.getInt("stack", 1))));
    }

    @Override public ContentDefinition definition() { return definition; }
    public GameplayValues values() { return ContentRegistry.gameplay(definition); }
    public String function() { return values().getString("function", "passive").toLowerCase(Locale.ROOT); }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return switch (function()) {
            case "binoculars" -> UseAnim.SPYGLASS;
            case "canteen" -> UseAnim.DRINK;
            case "medical_kit" -> UseAnim.BOW;
            default -> UseAnim.NONE;
        };
    }

    @Override
    public int getUseDuration(ItemStack stack) {
        return switch (function()) {
            case "binoculars" -> 1200;
            case "canteen" -> 32;
            case "medical_kit" -> Math.max(10, values().getInt("use_ticks", 40));
            default -> 0;
        };
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        switch (function()) {
            case "binoculars" -> {
                HnaSounds.get("equipment.binoculars").ifPresent(s -> player.playSound(s, 0.6f, 1f));
                player.startUsingItem(hand);
                return InteractionResultHolder.consume(stack);
            }
            case "canteen" -> {
                BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
                if (hit.getType() == HitResult.Type.BLOCK && level.getFluidState(hit.getBlockPos()).is(FluidTags.WATER)) {
                    if (stack.getDamageValue() > 0) {
                        stack.setDamageValue(0);
                        level.playSound(player, player.getX(), player.getY(), player.getZ(), SoundEvents.BOTTLE_FILL, SoundSource.PLAYERS, 1f, 1f);
                        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
                    }
                }
                if (stack.getDamageValue() >= stack.getMaxDamage() - 1) {
                    if (!level.isClientSide) player.displayClientMessage(Component.translatable("hna.equipment.canteen_empty"), true);
                    return InteractionResultHolder.fail(stack);
                }
                player.startUsingItem(hand);
                return InteractionResultHolder.consume(stack);
            }
            case "medical_kit" -> {
                if (player.getHealth() >= player.getMaxHealth()) return InteractionResultHolder.fail(stack);
                HnaSounds.get("equipment.bandage").ifPresent(s -> player.playSound(s, 0.7f, 1f));
                player.startUsingItem(hand);
                return InteractionResultHolder.consume(stack);
            }
            case "storage" -> {
                if (!level.isClientSide) StorageMenus.open((ServerPlayer) player, hand, stack, Math.max(1, Math.min(6, values().getInt("rows", 1))));
                return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
            }
            case "field_telephone" -> {
                if (!level.isClientSide) call((ServerPlayer) player, stack);
                return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
            }
            case "toolkit" -> {
                InteractionHand other = hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
                ItemStack target = player.getItemInHand(other);
                if (!(target.getItem() instanceof FirearmItem) || !target.isDamaged()) {
                    if (!level.isClientSide) player.displayClientMessage(Component.translatable("hna.equipment.toolkit_hint"), true);
                    return InteractionResultHolder.fail(stack);
                }
                if (!level.isClientSide) {
                    target.setDamageValue(Math.max(0, target.getDamageValue() - values().getInt("repair", 100)));
                    HnaSounds.get("equipment.toolkit").ifPresent(s -> level.playSound(null, player.getX(), player.getY(), player.getZ(), s, SoundSource.PLAYERS, 0.8f, 1f));
                    stack.hurtAndBreak(1, player, p -> p.broadcastBreakEvent(hand));
                    player.getCooldowns().addCooldown(this, 20);
                }
                return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
            }
            default -> { return InteractionResultHolder.pass(stack); }
        }
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (level.isClientSide) return stack;
        GameplayValues g = values();
        switch (function()) {
            case "canteen" -> {
                if (entity instanceof Player p) p.getFoodData().eat(g.getInt("food", 1), (float) g.getDouble("saturation", 0.6));
                entity.removeEffect(MobEffects.HUNGER);
                stack.hurtAndBreak(1, entity, e -> {});
                if (stack.isEmpty()) return stack;
                if (stack.getDamageValue() >= stack.getMaxDamage()) stack.setDamageValue(stack.getMaxDamage() - 1);
            }
            case "medical_kit" -> {
                entity.heal((float) g.getDouble("heal", 6));
                int regen = g.getInt("regeneration_ticks", 0);
                if (regen > 0) entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION, regen, 0));
                if (entity instanceof Player p && !p.getAbilities().instabuild) stack.hurtAndBreak(1, entity, e -> e.broadcastBreakEvent(entity.getUsedItemHand()));
                if (entity instanceof Player p) p.getCooldowns().addCooldown(this, g.getInt("cooldown", 60));
            }
            default -> {}
        }
        return stack;
    }

    /** Canteens keep at least one sip of durability so they are refilled, never destroyed. */
    @Override
    public <T extends LivingEntity> int damageItem(ItemStack stack, int amount, T entity, Consumer<T> onBroken) {
        if (function().equals("canteen")) return Math.min(amount, Math.max(0, stack.getMaxDamage() - 1 - stack.getDamageValue()));
        return amount;
    }

    private void call(ServerPlayer caller, ItemStack stack) {
        if (caller.getCooldowns().isOnCooldown(this)) return;
        caller.getCooldowns().addCooldown(this, Math.max(20, values().getInt("cooldown", 200)));
        var nation = HncBridge.playerNation(caller.server, caller.getUUID());
        if (nation.isEmpty()) {
            caller.displayClientMessage(Component.translatable("hna.equipment.telephone_no_nation").withStyle(ChatFormatting.GRAY), true);
            return;
        }
        int range = HnaConfig.TELEPHONE_RANGE.get();
        BlockPos at = caller.blockPosition();
        Component msg = Component.translatable("hna.equipment.telephone_call", caller.getDisplayName(), at.getX(), at.getZ())
                .withStyle(ChatFormatting.DARK_AQUA);
        int reached = 0;
        for (ServerPlayer p : caller.server.getPlayerList().getPlayers()) {
            if (p.level() != caller.level() || p.distanceToSqr(caller) > (double) range * range) continue;
            var pn = HncBridge.playerNation(caller.server, p.getUUID());
            if (pn.isEmpty() || !pn.get().id().equals(nation.get().id())) continue;
            p.sendSystemMessage(msg);
            HnaSounds.get("equipment.telephone").ifPresent(s -> p.playNotifySound(s, SoundSource.PLAYERS, 0.8f, 1f));
            if (p != caller) reached++;
        }
        caller.displayClientMessage(Component.translatable("hna.equipment.telephone_sent", reached), true);
    }

    @Override
    public void appendHoverText(ItemStack stack, Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("hna.equipment.function." + function()).withStyle(ChatFormatting.GOLD));
        HistoricalItem.appendHistoricalTooltip(definition, tooltip);
    }

    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(dev.zeorez.historicalnationsarsenal.client.item.ClientItems.equipment(this));
    }
}
