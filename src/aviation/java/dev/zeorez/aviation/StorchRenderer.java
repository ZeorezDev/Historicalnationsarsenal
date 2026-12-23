package dev.zeorez.aviation;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.io.IOException;
import java.util.*;

@Mod.EventBusSubscriber(modid=Aviation.ID,bus=Mod.EventBusSubscriber.Bus.MOD,value=Dist.CLIENT)
public final class StorchRenderer extends EntityRenderer<Aviation.Storch> {
    private final ResourceLocation TEXTURE;
    private record Corner(float[] pos,float[] uv,float[] normal) {}
    private final Map<String,List<Corner>> groups=new LinkedHashMap<>();

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        Aviation.PLANES.forEach((id,type)->event.registerEntityRenderer(type.get(),ctx->new StorchRenderer(ctx,id)));
    }
    private StorchRenderer(EntityRendererProvider.Context ctx,String model) {
        super(ctx);
        TEXTURE=ResourceLocation.fromNamespaceAndPath(Aviation.ID,"textures/entity/"+model+".png");
        shadowRadius=Math.min(6,Airframe.ALL.get(model).span()*.14f);
        var v=new ArrayList<float[]>();
        var n=new ArrayList<float[]>();
        var uv=new ArrayList<float[]>();
        var id=ResourceLocation.fromNamespaceAndPath(Aviation.ID,"models/entity/"+model+".obj");
        try (var reader=Minecraft.getInstance().getResourceManager().openAsReader(id)) {
            List<Corner> part=null;
            for (String line;(line=reader.readLine())!=null;) {
                var row=line.split(" +");
                if (row[0].equals("o")) part=groups.computeIfAbsent(row[1],key->new ArrayList<>());
                if (row[0].startsWith("v")) {
                    var values=new float[row.length-1];
                    for (int i=1;i<row.length;i++) values[i-1]=Float.parseFloat(row[i]);
                    (row[0].equals("v")?v:row[0].equals("vt")?uv:n).add(values);
                } else if (row[0].equals("f") && part!=null) {
                    for (int i=1;i<=4;i++) {
                        var k=row[Math.min(i,row.length-1)].split("/");
                        part.add(new Corner(v.get(Integer.parseInt(k[0])-1),uv.get(Integer.parseInt(k[1])-1),
                                n.get(Integer.parseInt(k[2])-1)));
                    }
                }
            }
        } catch (IOException e) { throw new IllegalStateException(id.toString(),e); }
    }
    @Override public ResourceLocation getTextureLocation(Aviation.Storch p) { return TEXTURE; }
    @Override public boolean shouldRender(Aviation.Storch p,Frustum f,double x,double y,double z) {
        return p.shouldRender(x,y,z) && f.isVisible(p.getBoundingBox().inflate(p.frame().span()*.75));
    }
    private static void rotate(PoseStack pose,Axis axis,float degrees,double y,double z) {
        pose.translate(0,y,z);
        pose.mulPose(axis.rotationDegrees(degrees));
        pose.translate(0,-y,-z);
    }
    @Override public void render(Aviation.Storch p,float yaw,float delta,PoseStack pose,MultiBufferSource buffers,int light) {
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.mulPose(Axis.XP.rotationDegrees(p.getViewXRot(delta)));
        pose.mulPose(Axis.ZP.rotationDegrees(p.getRoll(delta)));
        var out=buffers.getBuffer(RenderType.entityTranslucent(TEXTURE));
        float turn=p.remoteControls()?p.remoteTurn:p.pressingInterpolatedX.getSmooth(delta);
        float pitch=p.remoteControls()?p.remotePitch:p.pressingInterpolatedZ.getSmooth(delta);
        float power=p.enginePower.getSmooth(delta);
        float propRot=p.engineRotation.getSmooth(delta);
        float wheelDeg=Mth.lerp(delta,p.oldWheelSpin,p.wheelSpin);
        for(var pair:groups.entrySet()) {
            pose.pushPose();
            String key=pair.getKey();
            float[] v=p.frame().pivots().get(key);
            if(v!=null) {
                pose.translate(v[0],v[1],v[2]);
                if(key.startsWith("prop")) {
                    int idx=key.length()>4 && Character.isDigit(key.charAt(4))?key.charAt(4)-'0':0;
                    pose.mulPose(Axis.ZP.rotation(propRot*(1+.03f*(idx%2))+.78f*idx));
                }
                if(key.startsWith("rudder")) pose.mulPose(Axis.YP.rotationDegrees(-turn*21));
                if(key.equals("elevator")) pose.mulPose(Axis.XP.rotationDegrees(-pitch*19));
                if(key.startsWith("aileron")) pose.mulPose(Axis.XP.rotationDegrees(turn*(key.endsWith("L")?16:-16)));
                if(key.equals("stick")) {
                    pose.mulPose(Axis.XP.rotationDegrees(pitch*14));
                    pose.mulPose(Axis.ZP.rotationDegrees(-turn*14));
                }
                if(key.equals("throttle")) pose.mulPose(Axis.XP.rotationDegrees(power*36-14));
                if(key.startsWith("wheel") && p.frame().fixed()) pose.mulPose(Axis.XP.rotationDegrees(wheelDeg));
                if(key.startsWith("gear") && p.frame().retractable()){
                    float fraction=p.oldGear+(p.gear-p.oldGear)*delta;
                    if(fraction>=1){pose.popPose();continue;}
                    pose.mulPose((key.equals("gearC")?Axis.XP:Axis.ZP).rotationDegrees(fraction*(key.equals("gearL")?-88:88)));
                }
                pose.translate(-v[0],-v[1],-v[2]);
            } else switch(key) {
                case "propeller" -> rotate(pose,Axis.ZP,propRot*57.296f,2.017,1.972);
                case "left","right" -> rotate(pose,Axis.XP,p.walkDist*300,.314,0);
                // IA inputs: X is +1 for a left turn, Z is +1 when pushing the nose down. The nose points to +z and the
                // pilot's left is +x, so a left turn swings the rudder trailing edge to +x and a pull raises the elevator.
                case "rudder" -> rotate(pose,Axis.YP,-turn*21,2.46,-7.21);
                case "elevator" -> rotate(pose,Axis.XP,-pitch*19,2.396,-6.954);
                case "aileronL","aileronR" -> rotate(pose,Axis.XP,turn*
                        (pair.getKey().equals("aileronL")?16:-16),2.745,-1.538);
            }
            var matrix=pose.last();
            for(var q:pair.getValue()) {
                out.vertex(matrix.pose(),q.pos[0],q.pos[1],q.pos[2]).color(255,255,255,255)
                    .uv(q.uv[0],1-q.uv[1]).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light)
                    .normal(matrix.normal(),q.normal[0],q.normal[1],q.normal[2]).endVertex();
            }
            pose.popPose();
        }
        pose.popPose();
    }
}
