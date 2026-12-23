package dev.zeorez.aviation;

import net.minecraft.client.*;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

@Mod.EventBusSubscriber(modid=Aviation.ID,value=Dist.CLIENT)
public class FlightClient {
    static int t,age,oldFov;
    static String current="";
    static net.minecraft.world.entity.decoration.ArmorStand camera;
    @SubscribeEvent public static void client(TickEvent.ClientTickEvent e) {
        if (!Boolean.getBoolean("hna.flightTest") || e.phase!=TickEvent.Phase.END) return;
        var mc=Minecraft.getInstance();
        if (mc.level==null||mc.player==null) return;
        t++;
        if(FlightTest.t>=350){
            mc.options.keyDown.setDown(false);
            mc.options.keyJump.setDown(false);
            mc.options.keyLeft.setDown(false);
            String next=FlightTest.gallery;
            if(FlightTest.flying && !next.equals("done")){
                if(mc.getCameraEntity()!=mc.player)mc.setCameraEntity(mc.player);
                int elapsed=FlightTest.run;
                mc.options.setCameraType(elapsed>=66 && elapsed<=82?CameraType.FIRST_PERSON:CameraType.THIRD_PERSON_BACK);
                mc.options.keyUp.setDown(elapsed>=1 && elapsed<18);
                mc.options.keyDown.setDown(elapsed>=18 && elapsed<49);
                if(Boolean.getBoolean("hna.film") && mc.player.isPassenger() && t%2==0){
                    mc.options.hideGui=false;
                    Screenshot.grab(mc.gameDirectory,"film_"+next+"_"+(10000+t)+".png",mc.getMainRenderTarget(),msg->{});
                }
                if(mc.player.getVehicle() instanceof Aviation.Storch plane && elapsed>=52){
                    int cut=FlightTest.cut();
                    boolean power=elapsed<cut;
                    plane.setEngineTarget(power?1:0);
                    mc.options.keyJump.setDown(power);
                    mc.options.keyDown.setDown(elapsed>92 && power && plane.getXRot()>-13);
                    mc.options.keyUp.setDown(!power && plane.getY()>-59 && plane.getXRot()<10);
                    mc.options.keyLeft.setDown(elapsed>cut-29 && elapsed<cut-16);
                    if((FlightTest.LAND || FlightTest.SHARD) && (elapsed==cut-16 || elapsed==cut-15)) Screenshot.grab(mc.gameDirectory,(FlightTest.water?"water_bank_":"bank_")+plane.frame().id()+".png",mc.getMainRenderTarget(),msg->{});
                    if(FlightTest.SHARD && (elapsed==60 || elapsed==cut-58)) Screenshot.grab(mc.gameDirectory,(FlightTest.water?"water_":"")+(elapsed==60?"run_":"fire_")+plane.frame().id()+".png",mc.getMainRenderTarget(),msg->{});
                    if(elapsed==80)mc.options.setCameraType(CameraType.FIRST_PERSON);
                    if(elapsed==80 || elapsed==81)Screenshot.grab(mc.gameDirectory,"seat_"+plane.frame().id()+".png",mc.getMainRenderTarget(),msg->{});
                }
                return;
            }
            if(next.equals("done")){
                mc.setCameraEntity(mc.player);
                mc.options.hideGui=false;
                if(oldFov!=0)mc.options.fov().set(oldFov);
                mc.stop();
                return;
            }
            if(FlightTest.CABIN && FlightTest.captured.equals(next) && mc.player.getVehicle() instanceof Aviation.Storch plane){
                if(mc.getCameraEntity()!=mc.player)mc.setCameraEntity(mc.player);
                mc.options.hideGui=false;
                mc.options.setCameraType(CameraType.FIRST_PERSON);
                if(FlightTest.age==10 || FlightTest.age==11)
                    Screenshot.grab(mc.gameDirectory,"seat_"+plane.frame().id()+".png",mc.getMainRenderTarget(),msg->{});
                return;
            }
            if(next.isEmpty() || FlightTest.captured.equals(next))return;
            if(!next.equals(current)){
                current=next;
                age=0;
                var f=Airframe.ALL.get(next);
                mc.options.setCameraType(CameraType.FIRST_PERSON);
                mc.options.hideGui=true;
                if(oldFov==0)oldFov=mc.options.fov().get();
                mc.options.fov().set(55);
                double d=Math.max(10.3,Math.max(f.span()*.94,f.length()*1.12)), z=110+f.nose()-f.length()*.5;
                camera=new net.minecraft.world.entity.decoration.ArmorStand(mc.level,48+d*.62,-60+d*.28+f.height()*.34-1.77,z+d*.785);
                camera.setYRot(141.7f);
                camera.setXRot(17.8f);
                camera.setYHeadRot(141.7f);
                camera.setOldPosAndRot();
                mc.setCameraEntity(camera);
            }
            if(++age>=35){
                Screenshot.grab(mc.gameDirectory,"fleet_"+next+".png",mc.getMainRenderTarget(),msg->LOGGER.info("[flight] {}",msg.getString()));
                FlightTest.captured=next;
            }
            return;
        }
        if (mc.player.getVehicle() instanceof Aviation.Storch plane) {
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            plane.setEngineTarget(1);
            // Immersive Aircraft airplane controls: W pushes the nose down, S pulls it up, Space opens the throttle.
            // Take-off: full throttle, let the tail-dragger roll at its ground attitude, then hold back gently to a 12 degree climb.
            mc.options.keyUp.setDown(false);
            mc.options.keyJump.setDown(true);
            mc.options.keyDown.setDown(t>215 && plane.getXRot()>-12);
            mc.options.keyLeft.setDown(t>=290 && t<335);
            if (t%25==0) LOGGER.info("[flight] client position {} pitch {} yaw {} roll {} propeller {}",plane.position(),plane.getXRot(),plane.getYRot(),plane.getRoll(),plane.engineRotation.getValue());
        }
        if (t==100||t==205||t==328) Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info("[flight] {}",msg.getString()));

    }
}
