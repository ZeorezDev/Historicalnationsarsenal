package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.compat.mts.TankMount;
import dev.zeorez.historicalnationsarsenal.network.*;
import mcinterface1201.*;
import minecrafttransportsimulator.entities.instances.*;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraftforge.client.event.ViewportEvent;
import java.util.*;

/** Local visual state only. Server snapshots recover late joins and passengers changing seats. */
public final class TankVisuals {
    private static final Map<EntityVehicleF_Physics,Visual> states=new WeakHashMap<>();
    private static int shake;
    // Camera#setPosition(Vec3) is protected in Forge 47. Mapped once for both dev and SRG.
    private static final java.lang.reflect.Method PLACE_CAMERA = net.minecraftforge.fml.util.ObfuscationReflectionHelper
            .findMethod(net.minecraft.client.Camera.class,"m_90581_",net.minecraft.world.phys.Vec3.class);
    private static class Visual {
        float yaw,pitch;
        int remaining,total,mg;
        double left,right;
    }
    /** Soviet crawler tractors of the hna_su pack: sprocket radius, track link pitch and half track gauge, metres. */
    private static final Map<String,double[]> CRAWLERS=Map.of(
            "su_kommunar",new double[]{.15,.17,.80}, "su_stz_3",new double[]{.21,.17,.7175},
            "su_s_60",new double[]{.20,.17,.94}, "su_s_65",new double[]{.20,.17,.94}, "su_dt_54",new double[]{.21,.17,.7175});
    private static double[] crawler(EntityVehicleF_Physics v) {
        return "hna_su".equals(v.definition.packID)?CRAWLERS.get(v.definition.systemName):null;
    }
    private static void set(EntityVehicleF_Physics v,String key,double n) {
        v.getOrCreateVariable("hna_"+key).setTo(n,false);
    }
    public static void accept(TurretPacket packet) {
        var mc=Minecraft.getInstance();
        if (mc.level==null || mc.player==null) return;
        var entity=WrapperWorld.getWrapperFor(mc.level).getEntity(packet.id());
        if (!(entity instanceof EntityVehicleF_Physics v) || !TankMount.supports(v)) return;
        var s=states.computeIfAbsent(v,k->new Visual());
        s.yaw=packet.yaw(); s.pitch=packet.pitch();
        s.remaining=packet.remaining(); s.total=packet.total(); s.mg=packet.mg();
        set(v,"yaw",s.yaw);
        set(v,"pitch",s.pitch);
        set(v,"hatch",packet.hatch()?1:0);
        if (packet.fired() && mc.player.getVehicle() instanceof BuilderEntityLinkedSeat b && b.entity instanceof PartSeat seat && seat.vehicleOn==v)
            shake=7;
    }
    public static void tick(Minecraft mc) {
        if (mc.level==null || mc.player==null) {states.clear(); shake=0; return;}
        if (mc.isPaused()) return;
        if (shake>0) shake--;
        boolean main=HnaClientForgeEvents.MAIN.consumeClick();
        boolean coax=HnaClientForgeEvents.COAX.consumeClick();
        if (mc.screen==null && mc.player.getVehicle() instanceof BuilderEntityLinkedSeat b && b.entity instanceof PartSeat seat && TankMount.gunner(seat)) {
            if (main) HnaNetwork.sendToServer(new TriggerPacket(false));
            else if (coax || HnaClientForgeEvents.COAX.isDown() && mc.player.tickCount%4==0) HnaNetwork.sendToServer(new TriggerPacket(true));
        }
        for (var v:WrapperWorld.getWrapperFor(mc.level).getEntitiesOfType(EntityVehicleF_Physics.class)) {
            boolean half="hna_de".equals(v.definition.packID) && "de_251_8".equals(v.definition.systemName);
            double[] crawler=crawler(v);
            if (!v.isValid) continue;
            if (crawler!=null) {track(v,states.computeIfAbsent(v,k->new Visual()),crawler[0],crawler[1],crawler[2]); continue;}
            if (!half && !TankMount.supports(v)) continue;
            var s=states.computeIfAbsent(v,k->new Visual());
            set(v,"kick",TankMount.recoil(s.remaining,s.total));
            set(v,"reload",s.remaining>0?Math.sin(Math.PI*s.remaining/s.total):0);
            set(v,"mg",s.mg/4.0);
            if (s.mg>0) s.mg--;
            if (s.remaining>0) s.remaining--;
            if (half) track(v,s,.314,.127,.899);
            else {var spec=TankMount.spec(v); track(v,s,spec.trackRadius(),spec.trackStep(),spec.trackHalf());}
        }
    }
    /** Each track moves by the hull's travel plus or minus its share of the turn; wheels and links follow it. */
    private static void track(EntityVehicleF_Physics v,Visual s,double radius,double step,double halfGauge) {
        double yaw=Math.toRadians(v.orientation.angles.y);
        double travel=(v.position.z-v.prevPosition.z)*Math.cos(yaw)+(v.position.x-v.prevPosition.x)*Math.sin(yaw);
        double arc=halfGauge*Math.toRadians(Mth.wrapDegrees(v.orientation.angles.y-v.prevOrientation.angles.y));
        s.left+=travel-arc;
        s.right+=travel+arc;
        set(v,"spinl",Math.toDegrees(s.left/radius)%360);
        set(v,"spinr",Math.toDegrees(s.right/radius)%360);
        set(v,"phasel",Math.IEEEremainder(s.left/step,1));
        set(v,"phaser",Math.IEEEremainder(s.right/step,1));
    }
    public static void shake(ViewportEvent.ComputeCameraAngles event) {
        var mc=Minecraft.getInstance();
        if (mc.player==null || !(mc.player.getVehicle() instanceof BuilderEntityLinkedSeat b)
                || !(b.entity instanceof PartSeat seat) || !TankMount.supports(seat.vehicleOn)) return;
        var v=seat.vehicleOn;
        if (TankMount.gunner(seat) && mc.options.getCameraType().isFirstPerson()) {
            var s=states.get(v);
            if (s!=null) {
                var gun=TankMount.bore(v,s.yaw,s.pitch,false,TankMount.recoil(s.remaining,s.total));
                var d=gun.direction();
                var spec=TankMount.spec(v);
                var optic=gun.start().add(d.scale(spec.opticForward())).add(0,spec.opticUp(),0);
                var hit=mc.level.clip(new net.minecraft.world.level.ClipContext(mc.player.getEyePosition(),optic,
                        net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE,mc.player));
                if (hit.getType()==net.minecraft.world.phys.HitResult.Type.MISS) {
                    try { PLACE_CAMERA.invoke(event.getCamera(),optic); }
                    catch (ReflectiveOperationException ex) { throw new IllegalStateException(ex); }
                    event.setYaw((float)Math.toDegrees(Math.atan2(-d.x,d.z)));
                    event.setPitch((float)Math.toDegrees(Math.atan2(-d.y,d.horizontalDistance())));
                    event.setRoll(0);
                }
            }
        }
        if (shake<=0) return;
        double f=shake-event.getPartialTick();
        event.setPitch(event.getPitch()+(float)(.135*f*Math.sin(2.7*f)));
        event.setRoll(event.getRoll()+(float)(.065*f*Math.cos(2.2*f)));
    }
}
