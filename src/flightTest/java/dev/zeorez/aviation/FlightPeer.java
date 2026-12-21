package dev.zeorez.aviation;

import net.minecraft.client.*;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

/** Two clients on an isolated flat dedicated world. Mount the pilot first, then the observer. */
@Mod.EventBusSubscriber(modid=Aviation.ID,value=Dist.CLIENT)
public final class FlightPeer {
    static int ticks;
    static boolean up;
    static double peak=-60;
    static float roll;
    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent event){
        if(!Boolean.getBoolean("hna.peerTest") || event.phase!=TickEvent.Phase.END) return;
        var mc=Minecraft.getInstance();
        if(mc.player==null || !(mc.player.getVehicle() instanceof Aviation.Storch plane) || plane.getPassengers().size()<2) return;
        boolean pilot=plane.getControllingPassenger()==mc.player;
        if(++ticks==1){
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            LOGGER.info("[peer] {} {} mounted {}",mc.player.getScoreboardName(),pilot,plane.getUUID());
        }
        if(pilot){
            boolean power=ticks>=25 && ticks<165;
            plane.setEngineTarget(power?1:0);
            mc.options.keyJump.setDown(power);
            mc.options.keyDown.setDown(ticks>75 && power && plane.getXRot()>-13);
            mc.options.keyUp.setDown(!power && plane.getY()>-59 && plane.getXRot()<10);
            mc.options.keyLeft.setDown(ticks>133 && ticks<150);
        }
        peak=Math.max(peak,plane.getY());
        roll=Math.max(roll,Math.abs(plane.getRoll()));
        up|=plane.gear>.9f;
        if(ticks%40==0) LOGGER.info("[peer] tick={} location={} gear={} roll={}",ticks,plane.position(),plane.gear,plane.getRoll());
        if(ticks==152 || ticks==315)Screenshot.grab(mc.gameDirectory,"peer"+ticks+".png",mc.getMainRenderTarget(),msg->{});
        if(ticks==335)LOGGER.info("[peer] {} peak={} bank={} up={} position={} gear={}",
                peak>-53 && roll>1 && up && plane.gear<.05f && plane.getY()<-59.8 && plane.getZ()>25?"PASS":"FAIL",
                peak+60,roll,up,plane.position(),plane.gear);
        if(ticks==385)mc.stop();
    }
}
