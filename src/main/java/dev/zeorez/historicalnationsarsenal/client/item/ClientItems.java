package dev.zeorez.historicalnationsarsenal.client.item;

import dev.zeorez.historicalnationsarsenal.registry.equipment.EquipmentItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

/** Client extensions for weapons and equipment: animated renderer and two-handed holding pose. */
public final class ClientItems {
    private ClientItems() {}

    public static IClientItemExtensions firearm(FirearmItem item) {
        return new IClientItemExtensions() {
            @Override public BlockEntityWithoutLevelRenderer getCustomRenderer() { return HnaItemRenderer.INSTANCE; }

            @Override
            public HumanoidModel.ArmPose getArmPose(LivingEntity entity, InteractionHand hand, ItemStack stack) {
                if (item.type().equals("grenade")) return HumanoidModel.ArmPose.ITEM;
                if (item.twoHanded()) return HumanoidModel.ArmPose.CROSSBOW_HOLD;
                return entity.isCrouching() ? HumanoidModel.ArmPose.BOW_AND_ARROW : HumanoidModel.ArmPose.ITEM;
            }
        };
    }

    public static IClientItemExtensions equipment(EquipmentItem item) {
        return new IClientItemExtensions() {
            @Override public BlockEntityWithoutLevelRenderer getCustomRenderer() { return HnaItemRenderer.INSTANCE; }
        };
    }

    public static IClientItemExtensions plain() {
        return new IClientItemExtensions() {
            @Override public BlockEntityWithoutLevelRenderer getCustomRenderer() { return HnaItemRenderer.INSTANCE; }
        };
    }
}
