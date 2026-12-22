package dev.zeorez.historicalnationsarsenal.naval.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Draws a vessel from its Blockbench OBJ export. Moving groups are named in the model (prop*, rudder*, anchor*,
 * turret*, barrel*, glass) and turn about the pivots listed in hulls.json. Geometry is parsed once per hull.
 */
public final class VesselRenderer extends EntityRenderer<NavalVessel> {
    /** One model group as flat arrays: per vertex x y z u v nx ny nz. */
    record Group(String name, float[] data) {}
    record Model(List<Group> groups, ResourceLocation texture) {}
    private static final Map<String, Model> MODELS = new HashMap<>();

    public VesselRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        shadowRadius = 0;
    }

    public static void clear() { MODELS.clear(); }

    static Model model(String id) {
        return MODELS.computeIfAbsent(id, key -> {
            var obj = ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "models/naval/" + key + ".obj");
            var tex = ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "textures/naval/" + key + ".png");
            var v = new ArrayList<float[]>();
            var n = new ArrayList<float[]>();
            var uv = new ArrayList<float[]>();
            var groups = new LinkedHashMap<String, List<Float>>();
            try (var reader = Minecraft.getInstance().getResourceManager().openAsReader(obj)) {
                List<Float> part = groups.computeIfAbsent("hull", k -> new ArrayList<>());
                for (String line; (line = reader.readLine()) != null; ) {
                    var row = line.trim().split(" +");
                    switch (row[0]) {
                        case "o", "g" -> part = groups.computeIfAbsent(row.length > 1 ? row[1] : "hull", k -> new ArrayList<>());
                        case "v", "vt", "vn" -> {
                            var values = new float[row.length - 1];
                            for (int i = 1; i < row.length; i++) values[i - 1] = Float.parseFloat(row[i]);
                            (row[0].equals("v") ? v : row[0].equals("vt") ? uv : n).add(values);
                        }
                        case "f" -> {
                            for (int i = 1; i <= 4; i++) {
                                var k = row[Math.min(i, row.length - 1)].split("/");
                                float[] p = v.get(Integer.parseInt(k[0]) - 1);
                                float[] t = k.length > 1 && !k[1].isEmpty() ? uv.get(Integer.parseInt(k[1]) - 1) : new float[]{0, 0};
                                float[] nn = k.length > 2 ? n.get(Integer.parseInt(k[2]) - 1) : new float[]{0, 1, 0};
                                part.add(p[0]); part.add(p[1]); part.add(p[2]); part.add(t[0]); part.add(1 - t[1]);
                                part.add(nn[0]); part.add(nn[1]); part.add(nn[2]);
                            }
                        }
                        default -> {}
                    }
                }
            } catch (IOException | RuntimeException e) {
                HistoricalNationsArsenal.LOGGER.error("[naval] cannot load {}", obj, e);
            }
            var out = new ArrayList<Group>();
            groups.forEach((name, list) -> {
                if (list.isEmpty()) return;
                float[] a = new float[list.size()];
                for (int i = 0; i < a.length; i++) a[i] = list.get(i);
                out.add(new Group(name, a));
            });
            return new Model(out, tex);
        });
    }

    @Override public ResourceLocation getTextureLocation(NavalVessel v) { return model(v.specId()).texture(); }

    @Override public boolean shouldRender(NavalVessel v, Frustum f, double x, double y, double z) {
        return v.spec() != null && f.isVisible(v.getBoundingBox().inflate(2));
    }

    @Override public void render(NavalVessel v, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        HullSpec spec = v.spec();
        if (spec == null) return;
        Model m = model(spec.id());
        var p = v.computePose(partial);
        pose.pushPose();
        // the entity renderer already translated to the interpolated position; apply the same rotations as VesselPose
        pose.mulPose(Axis.YP.rotation((float) -p.yaw));
        pose.mulPose(Axis.XP.rotation((float) -p.pitch));
        pose.mulPose(Axis.ZP.rotation((float) p.roll));
        dryRooms(v, spec, p, partial, pose, buffers);
        VertexConsumer solid = buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture()));
        float prop = Mth.lerp(partial, v.prevPropAngle, v.propAngle);
        float anchor = Mth.lerp(partial, v.prevAnchorDrop, v.anchorDrop);
        List<Group> glass = null;
        for (Group g : m.groups()) {
            if (g.name().startsWith("glass")) { (glass == null ? glass = new ArrayList<>() : glass).add(g); continue; }
            pose.pushPose();
            animate(v, spec, g.name(), pose, prop, anchor, partial);
            emit(pose, solid, g.data(), light, 255);
            pose.popPose();
        }
        if (spec.fishing()) {
            var rig=model("trawl_rig");
            var rigBuffer=buffers.getBuffer(RenderType.entityCutoutNoCull(rig.texture()));
            float drop=Mth.lerp(partial,v.netPrevious,v.netRender);
            pose.pushPose();
            pose.translate(0,spec.rig().y(),spec.rig().z());
            float rs=(float)spec.rig().scale();
            pose.scale(rs,rs,rs);
            for(Group g:rig.groups()){
                pose.pushPose();
                if(g.name().equals("net")){
                    pose.translate(0,2.7,-8.9);
                    pose.scale(1,.32f+drop*1.36f,1);
                    pose.translate(0,-2.7,8.9);
                }else if(g.name().equals("drum")){
                    pose.translate(0,1.55,-7.16);
                    pose.mulPose(Axis.XP.rotation(-drop*12));
                    pose.translate(0,-1.55,7.16);
                }
                emit(pose,rigBuffer,g.data(),light,255);
                pose.popPose();
            }
            pose.popPose();
        }
        if (glass != null) {
            VertexConsumer clear = buffers.getBuffer(RenderType.entityTranslucent(m.texture()));
            for (Group g : glass) emit(pose, clear, g.data(), light, 255);
        }
        pose.popPose();
        super.render(v, yaw, partial, pose, buffers, light);
    }

    /**
     * Compartments that reach below the waterline stay dry to the eye: a depth-only sheet just above the sea surface (below it when the
     * camera is lower) covers the room floor plan, so the water surface behind it is not drawn. Same principle as the vanilla boat.
     */
    private static void dryRooms(NavalVessel v, HullSpec spec, dev.zeorez.historicalnationsarsenal.naval.VesselPose p, float partial, PoseStack pose, MultiBufferSource buffers) {
        if (v.flag(NavalVessel.SINKING)) return;
        double y = Mth.lerp(partial, v.yo, v.getY()), sea = Math.round(y + v.depth() - .889) + .889 - y;
        if (Math.abs(sea) > spec.height()) return;
        double eye = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().y - y;
        VertexConsumer mask = null;
        for (HullSpec.Box r : spec.rooms()) {
            if (r.y0() >= sea || r.y1() <= sea) continue;
            if (mask == null) mask = buffers.getBuffer(RenderType.waterMask());
            double lift = eye > sea ? .07 : -.03;
            float[][] c = {{(float) r.x0(), (float) r.z0()}, {(float) r.x1(), (float) r.z0()}, {(float) r.x1(), (float) r.z1()}, {(float) r.x0(), (float) r.z1()}};
            float[] h = new float[4];
            for (int i = 0; i < 4; i++) h[i] = (float) (sea + lift - (p.toWorld(c[i][0], 0, c[i][1]).y - p.y));   // level with the sea although the deck is pitched
            var m = pose.last().pose();
            for (int i = 0; i < 4; i++) mask.vertex(m, c[i][0], h[i], c[i][1]).endVertex();
            for (int i = 3; i >= 0; i--) mask.vertex(m, c[i][0], h[i], c[i][1]).endVertex();
        }
    }

    private static void animate(NavalVessel v, HullSpec spec, String name, PoseStack pose, float prop, float anchor, float partial) {
        if (name.startsWith("turret_")) {
            int gi = gunIndex(name, 7, spec.guns().size());
            if (gi >= 0) {
                HullSpec.Gun gun = spec.guns().get(gi);
                pose.translate(gun.x(), gun.y(), gun.z());
                pose.mulPose(Axis.YP.rotationDegrees(v.gunBearing(gi, partial) - gun.stow()));
                pose.translate(-gun.x(), -gun.y(), -gun.z());
            }
            return;
        }
        if (name.startsWith("barrel_")) {
            int gi = gunIndex(name, 7, spec.guns().size());
            if (gi >= 0) {
                HullSpec.Gun gun = spec.guns().get(gi);
                double ty = gun.y() + gun.axis();
                float b = v.gunBearing(gi, partial), el = v.gunElevation(gi, partial), rec = (float) v.gunRecoil(gi, partial);
                pose.translate(gun.x(), ty, gun.z());
                pose.mulPose(Axis.YP.rotationDegrees(b));
                pose.mulPose(Axis.XP.rotationDegrees(-el));
                pose.translate(0, 0, -rec);
                pose.mulPose(Axis.YP.rotationDegrees(-gun.stow()));
                pose.translate(-gun.x(), -ty, -gun.z());
            }
            return;
        }
        HullSpec.Pivot pivot = null;
        for (HullSpec.Pivot pv : spec.pivots()) if (pv.group().equals(name)) { pivot = pv; break; }
        if (pivot == null) return;
        pose.translate(pivot.x(), pivot.y(), pivot.z());
        if (name.startsWith("prop")) pose.mulPose(Axis.ZP.rotation(name.endsWith("L") ? -prop : prop));
        else if (name.startsWith("rudder")) pose.mulPose(Axis.YP.rotationDegrees(-v.rudder() * 32));
        else if (name.startsWith("anchor")) pose.translate(0, -anchor * 2.5, 0);
        pose.translate(-pivot.x(), -pivot.y(), -pivot.z());
    }

    private static int gunIndex(String name, int prefixLen, int count) {
        try {
            int i = Integer.parseInt(name.substring(prefixLen));
            return i >= 0 && i < count ? i : -1;
        } catch (NumberFormatException e) { return -1; }
    }

    static void emit(PoseStack pose, VertexConsumer out, float[] d, int light, int alpha) {
        var last = pose.last();
        var mat = last.pose();
        var nrm = last.normal();
        for (int i = 0; i < d.length; i += 8) {
            out.vertex(mat, d[i], d[i + 1], d[i + 2]).color(255, 255, 255, alpha).uv(d[i + 3], d[i + 4])
                    .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(nrm, d[i + 5], d[i + 6], d[i + 7]).endVertex();
        }
    }
}
