package dev.zeorez.historicalnationsarsenal.client.item;

import dev.zeorez.historicalnationsarsenal.country.Commonwealth;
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
            public boolean applyForgeHandTransform(com.mojang.blaze3d.vertex.PoseStack pose,
                    net.minecraft.client.player.LocalPlayer player, net.minecraft.world.entity.HumanoidArm arm,
                    ItemStack stack, float partialTick, float equip, float swing) {
                if (Commonwealth.strict(item.definition().country()) && arm == player.getMainArm()) {
                    float blend = dev.zeorez.historicalnationsarsenal.client.HnaClientForgeEvents.aim(partialTick);
                    int side = arm == net.minecraft.world.entity.HumanoidArm.RIGHT ? 1 : -1;
                    if (Commonwealth.PROFILES.contains(item.definition().country()) && item.usesMagazine()) {
                        // Offset the sights from the crosshair for top-fed weapons.
                        boolean offset = item.type().equals("mg") || item.definition().id().equals("gb_owen")
                                || item.definition().id().equals("gb_boys");
                        // Rotate around the first-person model's grip, keeping the sight line level.
                        pose.translate(side * (.354 - (offset ? .225 : .354) * blend),
                                (offset ? .03 : .067) * blend, -.789 - .08 * blend);
                        pose.mulPose(com.mojang.math.Axis.YP.rotationDegrees(side * 13 * blend));
                        pose.translate(-side * .354, 0, .789);
                    } else if (item.definition().country().equals("soviet_union")) {
                        pose.translate(-side * .39 * blend, .17 * blend, -.04 * blend);
                    }
                }
                return false; // Continue vanilla hand motion and the shared BEWLR animation.
            }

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
