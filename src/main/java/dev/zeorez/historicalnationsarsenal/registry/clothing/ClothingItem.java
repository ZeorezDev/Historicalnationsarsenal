package dev.zeorez.historicalnationsarsenal.registry.clothing;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.content.GameplayValues;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.function.Consumer;

/**
 * The single shared implementation for every wearable definition (uniforms, headgear, civilian and
 * industrial clothing). Ordinary armor rules apply. Wearing clothing grants no rank, office or
 * permission of any kind.
 */
public final class ClothingItem extends ArmorItem implements HistoricalItem {
    private static final UUID[] SLOT_UUIDS = {
            UUID.fromString("8b1c3a4e-5d2f-4a61-9b0e-1f2a3b4c5d01"), // feet
            UUID.fromString("8b1c3a4e-5d2f-4a61-9b0e-1f2a3b4c5d02"), // legs
            UUID.fromString("8b1c3a4e-5d2f-4a61-9b0e-1f2a3b4c5d03"), // chest
            UUID.fromString("8b1c3a4e-5d2f-4a61-9b0e-1f2a3b4c5d04")  // head
    };

    private final ContentDefinition definition;

    public ClothingItem(ContentDefinition def) {
        super(new DefinitionArmorMaterial(def), typeOf(def), new Properties());
        this.definition = def;
    }

    public static ArmorItem.Type typeOf(ContentDefinition def) {
        return switch (def.gameplay().getString("slot", "").toLowerCase(Locale.ROOT)) {
            case "head" -> Type.HELMET;
            case "chest" -> Type.CHESTPLATE;
            case "legs" -> Type.LEGGINGS;
            case "feet" -> Type.BOOTS;
            default -> throw new IllegalArgumentException(def.id() + ": gameplay.slot must be head, chest, legs or feet");
        };
    }

    @Override public ContentDefinition definition() { return definition; }

    /** Protection values come from the effective (possibly server-overridden) gameplay values. */
    @Override
    @SuppressWarnings("deprecation")
    public Multimap<Attribute, AttributeModifier> getDefaultAttributeModifiers(EquipmentSlot slot) {
        if (slot != getEquipmentSlot()) return ImmutableMultimap.of();
        GameplayValues g = ContentRegistry.gameplay(definition);
        UUID uuid = SLOT_UUIDS[slot.getIndex()];
        ImmutableMultimap.Builder<Attribute, AttributeModifier> b = ImmutableMultimap.builder();
        b.put(Attributes.ARMOR, new AttributeModifier(uuid, "Armor modifier", g.getInt("protection", 1), AttributeModifier.Operation.ADDITION));
        double tough = g.getDouble("toughness", 0);
        if (tough > 0) b.put(Attributes.ARMOR_TOUGHNESS, new AttributeModifier(uuid, "Armor toughness", tough, AttributeModifier.Operation.ADDITION));
        double kb = g.getDouble("knockback_resistance", 0);
        if (kb > 0) b.put(Attributes.KNOCKBACK_RESISTANCE, new AttributeModifier(uuid, "Armor knockback resistance", kb, AttributeModifier.Operation.ADDITION));
        return b.build();
    }

    @Override
    public String getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, String type) {
        return HistoricalNationsArsenal.MODID + ":" + definition.model().texture();
    }

    @Override
    public void appendHoverText(ItemStack stack, Level level, List<Component> tooltip, TooltipFlag flag) {
        HistoricalItem.appendHistoricalTooltip(definition, tooltip);
    }

    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(dev.zeorez.historicalnationsarsenal.client.armor.ClientClothing.extensions(this::definition));
    }
}
