package dev.zeorez.historicalnationsarsenal.registry.clothing;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.GameplayValues;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Armor material derived from one definition's abstract gameplay values. Defaults are deliberately
 * low: ordinary clothing protects about as much as leather, civilian clothing barely at all.
 */
public final class DefinitionArmorMaterial implements ArmorMaterial {
    private final ContentDefinition def;
    private final GameplayValues g;

    public DefinitionArmorMaterial(ContentDefinition def) {
        this.def = def;
        this.g = def.gameplay();
    }

    @Override public int getDurabilityForType(ArmorItem.Type type) { return Math.max(1, g.getInt("durability", 80)); }
    @Override public int getDefenseForType(ArmorItem.Type type) { return Math.max(0, g.getInt("protection", 1)); }
    @Override public int getEnchantmentValue() { return g.getInt("enchantability", 10); }
    @Override public float getToughness() { return (float) g.getDouble("toughness", 0); }
    @Override public float getKnockbackResistance() { return (float) g.getDouble("knockback_resistance", 0); }
    @Override public String getName() { return HistoricalNationsArsenal.MODID + ":" + def.id(); }

    @Override
    public SoundEvent getEquipSound() {
        return switch (g.getString("equip_sound", "leather")) {
            case "iron" -> SoundEvents.ARMOR_EQUIP_IRON;
            case "chain" -> SoundEvents.ARMOR_EQUIP_CHAIN;
            case "turtle" -> SoundEvents.ARMOR_EQUIP_TURTLE;
            case "generic" -> SoundEvents.ARMOR_EQUIP_GENERIC;
            default -> SoundEvents.ARMOR_EQUIP_LEATHER;
        };
    }

    @Override
    public Ingredient getRepairIngredient() {
        String id = g.getString("repair_item", "minecraft:leather");
        Item item = ForgeRegistries.ITEMS.getValue(ResourceLocation.tryParse(id));
        return Ingredient.of(item == null || item == Items.AIR ? Items.LEATHER : item);
    }
}
