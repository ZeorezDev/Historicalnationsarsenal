package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.client.HnaClientForgeEvents;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.network.*;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.*;

@Mod.EventBusSubscriber(modid=Aviation.ID,value=Dist.CLIENT)
public final class FlightControls {
    private static final Map<Aviation.Storch,Integer> SEEN_SHOTS=new WeakHashMap<>();
    private static final Map<Aviation.Storch,Float> LAST_TARGET=new WeakHashMap<>();
    private static int shakeTicks;

    @SubscribeEvent public static void instruments(net.minecraftforge.client.event.RenderGuiEvent.Post event){
        var mc=Minecraft.getInstance();
        if(mc.player==null || mc.screen!=null || mc.options.hideGui || !(mc.player.getVehicle() instanceof Aviation.Storch plane)
                || plane.getControllingPassenger()!=mc.player) return;
        var f=plane.frame();
        String gearKey=f.seaplane() && !f.amphibian()?"hna.flight.hull":
                !f.retractable()?"hna.flight.fixed":
                plane.gear>.95f?"hna.flight.up":plane.gear<.05f?"hna.flight.down":"hna.flight.moving";
        var status=net.minecraft.network.chat.Component.translatable(gearKey);
        if(f.armed()) status.append("  |  ").append(net.minecraft.network.chat.Component.translatable(
                plane.reload()>0?"hna.flight.reload":"hna.flight.ammo",plane.getEntityData().get(Aviation.Storch.AMMO)));
        var graphics=event.getGuiGraphics();
        int x=graphics.guiWidth()-mc.font.width(status)-10,y=graphics.guiHeight()-62;
        graphics.fill(x-4,y-3,graphics.guiWidth()-6,y+11,0x950b1720);
        graphics.drawString(mc.font,status,x,y,0xffe4f1eb);
    }

    @SubscribeEvent public static void camera(ViewportEvent.ComputeCameraAngles event){
        if(shakeTicks<=0) return;
        var mc=Minecraft.getInstance();
        if(mc.player==null || !(mc.player.getVehicle() instanceof Aviation.Storch)) return;
        double intensity=HnaConfig.SHAKE.get();
        if(intensity<=0) return;
        double f=(shakeTicks-event.getPartialTick())*.55;
        event.setPitch(event.getPitch()+(float)(.11*intensity*f*Math.sin(3.4*f)));
        event.setRoll(event.getRoll()+(float)(.07*intensity*f*Math.cos(2.9*f)));
    }

    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent event){
        if(event.phase!=TickEvent.Phase.END) return;
        var mc=Minecraft.getInstance();
        if(mc.level==null || mc.player==null || mc.isPaused()) return;
        if(shakeTicks>0) shakeTicks--;
        if(mc.screen==null && mc.player.getVehicle() instanceof Aviation.Storch plane
                && plane.getControllingPassenger()==mc.player) {
            if(plane.frame().armed() && HnaClientForgeEvents.MAIN.isDown() && mc.player.tickCount%3==0)
                HnaNetwork.sendToServer(new TriggerPacket(false));
            float tgt=plane.getEngineTarget();
            Float prev=LAST_TARGET.put(plane,tgt);
            if(prev!=null && Math.abs(tgt-prev)>.18f) {
                var click=Aviation.AUX_SOUNDS.get("cockpit_control");
                if(click!=null) mc.level.playLocalSound(plane.getX(),plane.getY()+1,plane.getZ(),
                        click.get(),SoundSource.PLAYERS,.32f,.95f+tgt*.2f,false);
            }
            double airspeed=plane.getDeltaMovement().length();
            if(!plane.parkedSurface() && airspeed>.34 && mc.player.tickCount%24==0) {
                var wind=Aviation.AUX_SOUNDS.get("flight_wind");
                if(wind!=null) mc.level.playLocalSound(plane.getX(),plane.getY()+1,plane.getZ(),
                        wind.get(),SoundSource.AMBIENT,(float)Math.min(.38,airspeed*.35),(float)(.85+Math.min(.35,airspeed*.25)),false);
            }
        }
        int quality=HnaConfig.EFFECTS.get();
        for(var plane:mc.level.getEntitiesOfClass(Aviation.Storch.class,mc.player.getBoundingBox().inflate(96))) {
            if(!plane.isAlive()) continue;
            var f=plane.frame();
            int seq=plane.getEntityData().get(Aviation.Storch.SHOT_SEQ);
            Integer oldSeq=SEEN_SHOTS.put(plane,seq);
            if(oldSeq!=null && seq!=oldSeq) {
                if(mc.player.getVehicle()==plane) shakeTicks=5;
                if(quality>0) emitMuzzleEffects(mc,plane,f,quality);
            }
            if(quality<=0 || mc.player.distanceToSqr(plane)>88*88) continue;
            emitEngineAndAtmosphericEffects(mc,plane,f,quality);
        }
    }

    private static void emitMuzzleEffects(Minecraft mc,Aviation.Storch plane,Airframe f,int quality) {
        var rng=mc.level.random;
        var dir=Vec3.directionFromRotation(plane.getXRot(),plane.getYRot());
        List<float[]> pts=(f.muzzles()!=null && !f.muzzles().isEmpty())?f.muzzles():List.of(new float[]{0,f.y(),f.nose()+.35f});
        for(float[] m:pts) {
            if(m==null || m.length<3) continue;
            Vec3 pos=AirCombat.localToWorld(plane,m[0],m[1],m[2]);
            mc.level.addParticle(ParticleTypes.FLAME,pos.x,pos.y,pos.z,dir.x*.18,dir.y*.18,dir.z*.18);
            for(int i=0;i<quality*2;i++) {
                mc.level.addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE,pos.x,pos.y,pos.z,
                        dir.x*.08+rng.nextGaussian()*.03,dir.y*.08+.02,dir.z*.08+rng.nextGaussian()*.03);
            }
        }
    }

    private static void emitEngineAndAtmosphericEffects(Minecraft mc,Aviation.Storch plane,Airframe f,int quality) {
        var rng=mc.level.random;
        float pwr=plane.getEnginePower();
        // Engine exhaust / startup cough / jet turbine plume
        if(pwr>.06f && mc.player.tickCount%Math.max(1,4-quality)==0) {
            List<float[]> ex=(f.exhausts()!=null && !f.exhausts().isEmpty())?f.exhausts()
                    :List.of(new float[]{0,f.y(),f.jet()?-f.length()*.42f:f.nose()-.9f});
            var back=Vec3.directionFromRotation(plane.getXRot(),plane.getYRot()).scale(f.jet()?-.32:-.12);
            for(float[] pt:ex) {
                if(pt==null || pt.length<3) continue;
                Vec3 pos=AirCombat.localToWorld(plane,pt[0],pt[1],pt[2]);
                if(f.jet()) {
                    mc.level.addParticle(pwr>.72f?ParticleTypes.FLAME:ParticleTypes.SMOKE,pos.x,pos.y,pos.z,
                            back.x+rng.nextGaussian()*.015,back.y,back.z+rng.nextGaussian()*.015);
                    if(quality>=2) mc.level.addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE,pos.x,pos.y,pos.z,
                            back.x*.7,back.y*.7+.01,back.z*.7);
                } else if(plane.engineSpinUpStrength>.12f || rng.nextFloat()<.45f) {
                    mc.level.addParticle(plane.engineSpinUpStrength>.15f?ParticleTypes.CAMPFIRE_COSY_SMOKE:ParticleTypes.SMOKE,
                            pos.x,pos.y,pos.z,back.x+rng.nextGaussian()*.02,back.y+.015,back.z+rng.nextGaussian()*.02);
                }
            }
        }
        // Progressive damage smoke and sparks
        float hp=plane.getHealth();
        if(hp<.65f && mc.player.tickCount%Math.max(1,3-Math.min(2,quality))==0) {
            Vec3 dmg=AirCombat.localToWorld(plane,(rng.nextFloat()-.5f)*f.body()*.4f,f.y(),f.jet()?-1.2f:f.nose()-1.1f);
            mc.level.addParticle(hp<.35f?ParticleTypes.LARGE_SMOKE:ParticleTypes.CAMPFIRE_COSY_SMOKE,
                    dmg.x,dmg.y,dmg.z,rng.nextGaussian()*.02,.045,rng.nextGaussian()*.02);
            if(hp<.20f && rng.nextBoolean())
                mc.level.addParticle(ParticleTypes.LAVA,dmg.x,dmg.y,dmg.z,0,.04,0);
        }
        // Seaplane water spray wakes and propwash ground dust
        double spd=plane.getDeltaMovement().horizontalDistance();
        if(plane.seaplaneOnWater() && (spd>.08 || pwr>.35f)) {
            for(int s=-1;s<=1;s+=2) {
                Vec3 spray=AirCombat.localToWorld(plane,s*f.body()*.52f,.15f,.35f);
                mc.level.addParticle(ParticleTypes.SPLASH,spray.x,spray.y,spray.z,s*.08,.16,0);
                if(spd>.22 && quality>=2)
                    mc.level.addParticle(ParticleTypes.CLOUD,spray.x,spray.y+.06,spray.z,s*.05,.04,0);
            }
        } else if(plane.onGround() && pwr>.35f && mc.player.tickCount%(5-quality)==0) {
            Vec3 wash=AirCombat.localToWorld(plane,(rng.nextFloat()-.5f)*1.4f,.08f,-1.4f);
            BlockPos below=BlockPos.containing(wash.x,plane.getY()-.2,wash.z);
            var st=mc.level.getBlockState(below);
            if(!st.isAir()) mc.level.addParticle(new BlockParticleOption(ParticleTypes.BLOCK,st),
                    wash.x,plane.getY()+.08,wash.z,0,.07,0);
        }
    }
}
