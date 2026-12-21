package dev.zeorez.historicalnationsarsenal.naval.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.zeorez.historicalnationsarsenal.naval.HarbourCrane;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

final class CraneRenderer implements BlockEntityRenderer<HarbourCrane.Hoist> {
    @Override public void render(HarbourCrane.Hoist tile,float partial,PoseStack pose,MultiBufferSource buffers,int light,int overlay) {
        if(tile.getLevel()==null) return;
        var model=VesselRenderer.model("harbour_crane");
        var out=buffers.getBuffer(RenderType.entityCutoutNoCull(model.texture()));
        double tick=tile.getLevel().getGameTime()-tile.lastLift+partial;
        double lift=tick>=0 && tick<50 ? 3.6*Math.pow(Math.sin(tick*Math.PI/50),2) : 0;
        pose.pushPose();
        pose.translate(.5,0,.5);
        pose.mulPose(Axis.YP.rotationDegrees(-tile.getBlockState().getValue(BlockStateProperties.HORIZONTAL_FACING).toYRot()));
        for(var group:model.groups()) {
            pose.pushPose();
            if(group.name().equals("hook")) pose.translate(0,lift,0);
            if(group.name().equals("cable")) {
                pose.translate(0,9.1,0);
                pose.scale(1,(float)(1-lift/5.6),1);
                pose.translate(0,-9.1,0);
            }
            VesselRenderer.emit(pose,out,group.data(),light,255);
            pose.popPose();
        }
        pose.popPose();
    }
}
