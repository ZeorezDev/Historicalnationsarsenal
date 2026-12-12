package dev.zeorez.historicalnationsarsenal.registry.equipment;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.GameplayValues;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.block.Block;

/** Tool tier from a definition: vanilla-comparable numbers, iron level unless the definition says otherwise. */
public record DefinitionTier(int uses, float speed, float damage, int level, int enchantability, String repair) implements Tier {
    public static DefinitionTier of(ContentDefinition def) {
        GameplayValues g = def.gameplay();
        return new DefinitionTier(g.getInt("durability", 250), (float) g.getDouble("speed", 6.0), (float) g.getDouble("attack_bonus", 2.0),
                g.getInt("tier", 2), g.getInt("enchantability", 10), g.getString("repair_item", "minecraft:iron_ingot"));
    }

    @Override public int getUses() { return uses; }
    @Override public float getSpeed() { return speed; }
    @Override public float getAttackDamageBonus() { return damage; }
    @Override public int getLevel() { return level; }
    @Override public int getEnchantmentValue() { return enchantability; }
    @Override public Ingredient getRepairIngredient() {
        var item = BuiltInRegistries.ITEM.get(new ResourceLocation(repair));
        return Ingredient.of(item == Items.AIR ? Items.IRON_INGOT : item);
    }
    @SuppressWarnings("deprecation")
    @Override public TagKey<Block> getTag() {
        return switch (level) { case 0 -> BlockTags.NEEDS_STONE_TOOL; case 1 -> BlockTags.NEEDS_STONE_TOOL; case 2 -> BlockTags.NEEDS_IRON_TOOL; default -> BlockTags.NEEDS_DIAMOND_TOOL; };
    }
}
