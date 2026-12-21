package dev.zeorez.historicalnationsarsenal.naval.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.NavalGunnery;
import dev.zeorez.historicalnationsarsenal.naval.NavalShell;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.io.IOException;
import java.util.ArrayList;

/**
 * Renders a 3D ballistic naval shell oriented along its flight vector, together with a bright full-bright glowing
 * tracer streak behind the base so long-range naval gunnery salvos remain clearly visible across the sea.
 */
public final class NavalShellRenderer extends EntityRenderer<NavalShell> {
    private static final ResourceLocation SHELL_TEX = ResourceLocation.fromNamespaceAndPath(
            HistoricalNationsArsenal.MODID, "textures/entity/shell.png");
    private static final ResourceLocation TRACER_TEX = ResourceLocation.fromNamespaceAndPath(
            HistoricalNationsArsenal.MODID, "textures/naval/fx_atlas.png");

    private record Corner(float[] pos, float[] uv, float[] normal) {}
    private static Corner[] model;

    public NavalShellRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        shadowRadius = 0;
    }

    public static void clear() { model = null; }

    @Override
    public ResourceLocation getTextureLocation(NavalShell shell) { return SHELL_TEX; }

    private static Corner[] load() {
        var vertices = new ArrayList<float[]>();
        var normals = new ArrayList<float[]>();
        var tex = new ArrayList<float[]>();
        var result = new ArrayList<Corner>();
        var id = ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "models/entity/shell.obj");
        try (var in = Minecraft.getInstance().getResourceManager().openAsReader(id)) {
            for (String line; (line = in.readLine()) != null; ) {
                String[] row = line.trim().split(" +");
                if (row[0].startsWith("v")) {
                    var values = new float[row.length - 1];
                    for (int i = 1; i < row.length; i++) values[i - 1] = Float.parseFloat(row[i]);
                    (row[0].equals("v") ? vertices : row[0].equals("vt") ? tex : normals).add(values);
                } else if (row[0].equals("f")) {
                    for (int i = 1; i <= 4; i++) {
                        var k = row[Math.min(i, row.length - 1)].split("/");
                        result.add(new Corner(
                                vertices.get(Integer.parseInt(k[0]) - 1),
                                tex.get(Integer.parseInt(k[1]) - 1),
                                normals.get(Integer.parseInt(k[2]) - 1)));
                    }
                }
            }
        } catch (IOException | RuntimeException ex) {
            HistoricalNationsArsenal.LOGGER.error("[naval] cannot load {}", id, ex);
            return new Corner[0];
        }
        return result.toArray(Corner[]::new);
    }

    @Override
    public void render(NavalShell shell, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        if (model == null) model = load();
        NavalGunnery.Kind k = shell.kind();
        Vec3 v = shell.getDeltaMovement();
        if (v.lengthSqr() < 1e-6) v = new Vec3(0, 0, 1);

        pose.pushPose();
        pose.mulPose(Axis.YP.rotation((float) Math.atan2(v.x, v.z)));
        pose.mulPose(Axis.XP.rotation((float) -Math.atan2(v.y, v.horizontalDistance())));

        // 1. Solid 3D projectile body scaled by gun class
        pose.pushPose();
        float bodyScale = (float) (0.55 + 0.52 * k.scale);
        pose.scale(bodyScale, bodyScale, bodyScale * 1.15f);
        VertexConsumer solid = buffers.getBuffer(RenderType.entitySolid(SHELL_TEX));
        Matrix4f bm = pose.last().pose();
        Matrix3f bn = pose.last().normal();
        int shellLight = LightTexture.FULL_BRIGHT;
        for (Corner q : model) {
            solid.vertex(bm, q.pos[0], q.pos[1], q.pos[2]).color(255, 245, 220, 255)
                    .uv(q.uv[0], 1f - q.uv[1]).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(shellLight)
                    .normal(bn, q.normal[0], q.normal[1], q.normal[2]).endVertex();
        }
        pose.popPose();

        // 2. Glowing tracer tail ribbon (two crossed full-bright quads using fireball cell (2,0) of fx_atlas)
        VertexConsumer glow = buffers.getBuffer(RenderType.eyes(TRACER_TEX));
        Matrix4f gm = pose.last().pose();
        Matrix3f gn = pose.last().normal();
        float hw = (float) (0.09 + 0.11 * k.scale);
        float tail = (float) (1.6 + 2.4 * k.scale);
        float u0 = 0.004f, u1 = 0.246f, v0 = 0.504f, v1 = 0.746f;
        int full = LightTexture.FULL_BRIGHT;

        // Horizontal tracer fin
        glow.vertex(gm, -hw, 0f, 0.25f).color(255, 245, 210, 255).uv(u0, v1).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 0, 1, 0).endVertex();
        glow.vertex(gm, hw, 0f, 0.25f).color(255, 245, 210, 255).uv(u1, v1).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 0, 1, 0).endVertex();
        glow.vertex(gm, hw * 0.25f, 0f, -tail).color(255, 150, 60, 180).uv(u1, v0).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 0, 1, 0).endVertex();
        glow.vertex(gm, -hw * 0.25f, 0f, -tail).color(255, 150, 60, 180).uv(u0, v0).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 0, 1, 0).endVertex();

        // Vertical tracer fin
        glow.vertex(gm, 0f, -hw, 0.25f).color(255, 245, 210, 255).uv(u0, v1).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 1, 0, 0).endVertex();
        glow.vertex(gm, 0f, hw, 0.25f).color(255, 245, 210, 255).uv(u1, v1).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 1, 0, 0).endVertex();
        glow.vertex(gm, 0f, hw * 0.25f, -tail).color(255, 150, 60, 180).uv(u1, v0).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 1, 0, 0).endVertex();
        glow.vertex(gm, 0f, -hw * 0.25f, -tail).color(255, 150, 60, 180).uv(u0, v0).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(full).normal(gn, 1, 0, 0).endVertex();

        pose.popPose();
    }
}
