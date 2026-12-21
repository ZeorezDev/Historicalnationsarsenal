package dev.zeorez.historicalnationsarsenal;

import dev.zeorez.historicalnationsarsenal.compat.mts.TankMount;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;
import mcinterface1201.WrapperWorld;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID,value=Dist.CLIENT)
public class RangeClient {
    static boolean kick,round;
    static int seated;
    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e) {
        var mc=Minecraft.getInstance();
        if (!Boolean.getBoolean("hna.armorTest") || e.phase!=TickEvent.Phase.END || mc.level==null || mc.player==null) return;
        if (mc.player.isPassenger()) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            if (++seated==145) mc.player.turn(-200,-60);
            if (seated==177 && mc.player.getVehicle() instanceof mcinterface1201.BuilderEntityLinkedSeat b
                    && b.entity instanceof minecrafttransportsimulator.entities.instances.PartSeat seat) {
                var v=seat.vehicleOn;
                float yaw=(float)v.getOrCreateVariable("hna_yaw").currentValue;
                float pitch=(float)v.getOrCreateVariable("hna_pitch").currentValue;
                RangeTest.check("traverse and elevation "+yaw+" "+pitch,Math.abs(yaw)>5 && Math.abs(pitch)>2);
                var rig=v.animatedObjectSwitchboxes.get("$recoil");
                if (rig!=null) {
                    rig.runSwitchbox(0,true);
                    var tip=new minecrafttransportsimulator.baseclasses.Point3D(0,TankMount.spec(v).gunY(),TankMount.spec(v).gunZ()+TankMount.spec(v).muzzle()).transform(rig.netMatrix).rotate(v.orientation).add(v.position);
                    var expected=TankMount.bore(v,yaw,pitch,false,0).muzzle();
                    double error=expected.distanceTo(new net.minecraft.world.phys.Vec3(tip.x,tip.y,tip.z));
                    RangeTest.check("animated muzzle error "+error,error<.005);
                } else RangeTest.check("recoil switchbox exists",false);
            }
        }
        if(!round && !mc.level.getEntitiesOfClass(ArmourRound.class,mc.player.getBoundingBox().inflate(100)).isEmpty()) {
            round=true;
            HistoricalNationsArsenal.LOGGER.info("[range] PASS client round {}",mc.player.getName().getString());
        }
        for(var v:WrapperWorld.getWrapperFor(mc.level).getEntitiesOfType(EntityVehicleF_Physics.class))
            if (!kick && TankMount.supports(v) && v.getOrCreateVariable("hna_kick").currentValue>0) {
                HistoricalNationsArsenal.LOGGER.info("[range] PASS client recoil {}",mc.player.getName().getString());
                kick=true;
            }
    }
}
