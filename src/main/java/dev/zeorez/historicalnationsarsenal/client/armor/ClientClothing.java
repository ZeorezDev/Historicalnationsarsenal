package dev.zeorez.historicalnationsarsenal.client.armor;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import org.jetbrains.annotations.NotNull;

/** Client extension: swaps the vanilla armor model for the item's Blockbench geometry. */
public final class ClientClothing {
    private ClientClothing() {}

    /** The supplier is read at render time: Forge calls initializeClient from the Item constructor. */
    /** How far the wearer's armor head box sits above the vanilla position (0 for players and zombies). */
    static int headLift(HumanoidModel<?> original) {
        try {
            float minY = original.head.getRandomCube(RANDOM).minY;
            return Math.max(0, Math.round(-8 - minY));
        } catch (RuntimeException e) {
            return 0;
        }
    }

    private static final net.minecraft.util.RandomSource RANDOM = net.minecraft.util.RandomSource.create(0);

    public static IClientItemExtensions extensions(java.util.function.Supplier<ContentDefinition> def) {
        return new IClientItemExtensions() {
            @Override
            public @NotNull HumanoidModel<?> getHumanoidArmorModel(LivingEntity entity, ItemStack stack, EquipmentSlot slot, HumanoidModel<?> original) {
                HumanoidModel<?> m = GeoArmorModels.get(def.get().model().model(), headLift(original));
                return m == null ? original : m;
            }
        };
    }
}
