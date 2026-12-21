package dev.zeorez.historicalnationsarsenal.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import java.io.IOException;
import java.util.ArrayList;

/** Loads the small, immutable Blockbench OBJ once per resource reload. Triangles become degenerate quads. */
public final class RoundRenderer extends EntityRenderer<ArmourRound> {
    private static final ResourceLocation TEXTURE=ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID,"textures/entity/shell.png");
    private record Corner(float[] pos,float[] uv,float[] normal) {}
    private static Corner[] model;
    public RoundRenderer(EntityRendererProvider.Context context) { super(context); }
    public static void clear() { model=null; }
    @Override public ResourceLocation getTextureLocation(ArmourRound p) { return TEXTURE; }

    private static Corner[] load() {
        var vertices=new ArrayList<float[]>();
        var normals=new ArrayList<float[]>();
        var tex=new ArrayList<float[]>();
        var result=new ArrayList<Corner>();
        var id=ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID,"models/entity/shell.obj");
        try (var in=Minecraft.getInstance().getResourceManager().openAsReader(id)) {
            for (String line;(line=in.readLine())!=null;) {
                String[] row=line.split(" +");
                if (row[0].startsWith("v")) {
                    var values=new float[row.length-1];
                    for (int i=1;i<row.length;i++) values[i-1]=Float.parseFloat(row[i]);
                    (row[0].equals("v")?vertices:row[0].equals("vt")?tex:normals).add(values);
                } else if (row[0].equals("f")) {
                    for (int i=1;i<=4;i++) {
                        var k=row[Math.min(i,row.length-1)].split("/");
                        result.add(new Corner(vertices.get(Integer.parseInt(k[0])-1),tex.get(Integer.parseInt(k[1])-1),
                                normals.get(Integer.parseInt(k[2])-1)));
                    }
                }
            }
        } catch (IOException | RuntimeException ex) {
            HistoricalNationsArsenal.LOGGER.error("Cannot load {}",id,ex);
            return new Corner[0];
        }
        return result.toArray(Corner[]::new);
    }
    @Override public void render(ArmourRound p,float yaw,float partial,PoseStack pose,MultiBufferSource buffers,int light) {
        if (model==null) model=load();
        var v=p.getDeltaMovement();
        pose.pushPose();
        pose.mulPose(Axis.YP.rotation((float)Math.atan2(v.x,v.z)));
        pose.mulPose(Axis.XP.rotation((float)-Math.atan2(v.y,v.horizontalDistance())));
        if (p.light()) pose.scale(.38f,.38f,.55f);
        var out=buffers.getBuffer(RenderType.entitySolid(TEXTURE));
        for (var q:model) {
            out.vertex(pose.last().pose(),q.pos[0],q.pos[1],q.pos[2]).color(255,255,255,255)
                    .uv(q.uv[0],1-q.uv[1]).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light)
                    .normal(pose.last().normal(),q.normal[0],q.normal[1],q.normal[2]).endVertex();
        }
        pose.popPose();
    }
}
