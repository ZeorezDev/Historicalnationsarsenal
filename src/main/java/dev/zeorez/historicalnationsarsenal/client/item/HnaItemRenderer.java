package dev.zeorez.historicalnationsarsenal.client.item;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/**
 * Renders hand-held weapons and equipment from their Blockbench geometry and plays their Blockbench
 * animations ("fire" after each shot, "reload" stretched over the reload time, looping "idle"). The
 * GUI icon is a flat sprite chosen by the item model (forge:separate_transforms), so this renderer only
 * draws the 3D views. The model is placed in the same block space as a Java item model, so the item
 * model's display transforms position it in each view.
 */
public final class HnaItemRenderer extends BlockEntityWithoutLevelRenderer {
    public static final HnaItemRenderer INSTANCE = new HnaItemRenderer();

    private HnaItemRenderer() {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        if (!(stack.getItem() instanceof HistoricalItem hi)) return;
        ContentDefinition d = hi.definition();
        GeoItemModels.Model model = GeoItemModels.get(d.model().model());
        if (model == null) return;
        model.reset();
        animate(stack, d, model);

        pose.pushPose();
        pose.translate(0.5, 1.5, 0.5);
        pose.scale(-1, -1, 1);
        ResourceLocation tex = new ResourceLocation(HistoricalNationsArsenal.MODID, d.model().texture());
        model.root.render(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(tex)), light, OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    /** Render tests only: -Dhna.animpreview=<name> loops that animation on every rendered item. */
    private static final String PREVIEW = System.getProperty("hna.animpreview");

    private static void animate(ItemStack stack, ContentDefinition d, GeoItemModels.Model model) {
        String anim = d.model().animation();
        if (anim.isEmpty()) return;
        var mc = Minecraft.getInstance();
        if (mc.level == null) return;
        float now = mc.level.getGameTime() + mc.getFrameTime();
        if (PREVIEW != null) {
            var a = BedrockAnimations.get(anim, PREVIEW);
            if (a != null && a.length() > 0) a.apply(model, (now / 20f) % (a.length() + 0.5f));
            return;
        }

        var idle = BedrockAnimations.get(anim, "idle");
        if (idle != null) idle.apply(model, now / 20f);

        if (!(stack.getItem() instanceof FirearmItem)) return;
        if (FirearmStack.reloading(stack)) {
            var reload = BedrockAnimations.get(anim, "reload");
            if (reload != null) {
                float total = Math.max(1, FirearmStack.reloadEnd(stack) - FirearmStack.reloadStart(stack));
                float p = Math.min(1f, (now - FirearmStack.reloadStart(stack)) / total);
                reload.apply(model, p * reload.length());
            }
            return;
        }
        float sinceShot = (now - FirearmStack.lastShot(stack)) / 20f;
        var fire = BedrockAnimations.get(anim, "fire");
        if (fire != null && sinceShot >= 0 && sinceShot <= fire.length()) fire.apply(model, sinceShot);
    }
}
