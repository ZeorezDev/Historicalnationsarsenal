package dev.zeorez.historicalnationsarsenal.navaltest;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.naval.VesselPose;
import dev.zeorez.historicalnationsarsenal.naval.client.NavalEffects;
import net.minecraft.client.CameraType;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Client half of the naval test: real key input at the helm, walking on a moving deck, cameras and screenshots. */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, value = Dist.CLIENT)
public final class NavalTestClient {
    static int riding;
    static void multiplayer(Minecraft mc) {
        boolean captain=mc.player.getGameProfile().getName().equals("HelmTest");
        for(var ship:dev.zeorez.historicalnationsarsenal.naval.DeckPhysics.vessels(mc.level)) {
            if(!NavalTest.hull("de_ferry").equals(ship.specId()) || ship.spec()==null) continue;
            if(mc.player.getVehicle()!=ship) {
                if(++age%10!=0) return;
                var index=ship.stationsOfKind(captain?"helm":NavalTest.hull("de_ferry").equals("de_ferry")?"seat_ferry":"seat_deck").get(0);
                var station=ship.spec().stations().get(index);
                if(ship.stationWorld(station).distanceTo(mc.player.position())<5)
                    dev.zeorez.historicalnationsarsenal.network.HnaNetwork.sendToServer(
                        new dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Station(ship.getId(),index));
                return;
            }
            if(ship.getPassengers().size()!=2) return;
            riding++;
            if(captain && riding==15) mc.player.connection.sendCommand("hna vehicle claim HelmTest");
            if(captain && (riding==30 || riding==40 || riding==50))
                dev.zeorez.historicalnationsarsenal.network.HnaNetwork.sendToServer(
                    new dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Helm(ship.getId(),(byte)1,(byte)0,(byte)0,(byte)0));
            if(!captain && riding==80)
                dev.zeorez.historicalnationsarsenal.network.HnaNetwork.sendToServer(
                    new dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Helm(ship.getId(),(byte)-1,(byte)1,(byte)1,(byte)0));
            if(riding==125) {
                NavalTest.check(ship.speed()>.08 && ship.order()==3 && !ship.flag(NavalVessel.ANCHORED)
                    && ship.seatKind(mc.player).equals(captain?"helm":NavalTest.hull("de_ferry").equals("de_ferry")?"seat_ferry":"seat_deck"),"multiplayer two stations and passenger input refused",ship.speed(),ship.order(),ship.getPassengers().size(),ship.seatKind(mc.player));
                shot("mp_"+mc.player.getGameProfile().getName());
            }
            if(riding>=200) mc.stop();
            return;
        }
    }

    static String seen = "";
    static int age;
    static Vec3 mark;
    static double maxDev, groundTicks, samples;
    static ArmorStand camera;

    static void shot(String name) {
        Minecraft mc = Minecraft.getInstance();
        Screenshot.grab(mc.gameDirectory, "naval_" + name + ".png", mc.getMainRenderTarget(), m -> NavalTest.log("screenshot {}", name));
    }

    static NavalVessel vessel(Minecraft mc) {
        NavalVessel server = NavalTest.vessel;
        return server == null || mc.level == null ? null : mc.level.getEntity(server.getId()) instanceof NavalVessel v ? v : null;
    }

    static void press(KeyMapping k, int at, int... ticks) {
        boolean down = false;
        for (int t : ticks) if (at >= t && at < t + 2) down = true;
        k.setDown(down);
    }

    /** Puts a camera stand at a hull-relative point looking at another hull-relative point. */
    static void look(Minecraft mc, NavalVessel v, double x, double y, double z, double tx, double ty, double tz) {
        VesselPose p = v.pose();
        Vec3 eye = p.toWorld(x, y, z), at = p.toWorld(tx, ty, tz);
        if (camera == null) camera = new ArmorStand(mc.level, eye.x, eye.y, eye.z);
        Vec3 d = at.subtract(eye);
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z)), pitch = (float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance()));
        camera.moveTo(eye.x, eye.y - camera.getEyeHeight(), eye.z, yaw, pitch);
        camera.setYHeadRot(yaw);
        camera.setOldPosAndRot();
        mc.setCameraEntity(camera);
    }

    static void release(Minecraft mc) {
        mc.setCameraEntity(mc.player);
        mc.options.hideGui = false;
    }

    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e) {
        if (!NavalTest.ON || e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        if(NavalTest.PHASE2==11){ CrewTrial.client(mc);return; }
        if(NavalTest.PHASE2==6) { multiplayer(mc); return; }
        if (NavalTest.PHASE2 == 7) {
            if (!NavalTest.phase.equals(seen)) { seen = NavalTest.phase; age = 0; }
            age++;
            if (seen.equals("panel") && age == 40 && mc.screen != null)
                for (int i = 0; i < 30; i++) mc.screen.mouseScrolled(mc.getWindow().getGuiScaledWidth() / 2.0, mc.getWindow().getGuiScaledHeight() / 2.0, -1);
            if (seen.equals("panel") && age == 50) shot("navy_panel_" + mc.options.languageCode);
            if (seen.equals("done") && age == 40) mc.stop();
            return;
        }
        String phase = NavalTest.phase;
        if (!phase.equals(seen)) { seen = phase; age = 0; }
        age++;
        NavalVessel v = vessel(mc);
        var o = mc.options;
        if (NavalTest.PHASE2==3 && "1".equals(System.getenv("HNA_CAPTURE"))) {
            if (phase.startsWith("z1_")) GameplayCapture.frame(mc,phase,age);
            else if (phase.equals("done") && age==1) GameplayCapture.close();
        }
        if (NavalTest.PHASE2==5) { FleetTrial.client(mc,v,phase,age); return; }
        if (phase.startsWith("fleet_") && v!=null && v.spec()!=null) {
            o.hideGui=true;
            double len=v.spec().length();
            look(mc,v,len*.43+2,len*.19+2,len*.38+2,0,Math.max(1.7,len*.051),len*.095);
            if (age==17) {
                shot(phase);
                NavalTest.log("frame {} fps {} heapMiB {}",phase,mc.getFps(),
                    (Runtime.getRuntime().totalMemory()-Runtime.getRuntime().freeMemory())/1048576);
            }
            return;
        }
        if ((phase.equals("submerge") || phase.equals("underway")) && v!=null && v.spec()!=null) {
            if (age<190) look(mc,v,10,2,9,0,1,0);
            else {
                var r=v.spec().rooms().get(0);
                look(mc,v,0,r.y0()+1.54,r.z0()+.54,0,r.y0()+1.2,r.z1());
            }
            if (age==172 || age==215) shot("dive_"+age);
        }
        if (phase.equals("port") && camera!=null) {
            camera.moveTo(12,-38,-5,135,12);
            camera.setOldPosAndRot();
            mc.setCameraEntity(camera);
            if(age==42) shot("port");
        }
        switch (phase) {
            case "settle" -> {
                if (v == null) return;
                o.hideGui = true;
                look(mc, v, 9, 3.5, 11, 0, 2, 0);
                if (age == 45) shot("overview");
                if (age == 52) { look(mc, v, -8, 1.5, -12, 0, 2, -1); }
                if (age == 58) shot("stern_quarter");
            }
            case "helm" -> {
                if (age == 1) release(mc);
                o.setCameraType(CameraType.FIRST_PERSON);
                press(o.keyUp, age, 20, 26, 32);
                o.keyLeft.setDown(age >= 260 && age < 380);
                press(o.keyDown, age, 400, 404, 408);
                if (age == 650) KeyMapping.click(dev.zeorez.historicalnationsarsenal.naval.client.NavalClient.ANCHOR.getKey());
                if (age == 655) KeyMapping.click(dev.zeorez.historicalnationsarsenal.naval.client.NavalClient.HORN.getKey());
                o.keyShift.setDown(age >= 690 && age < 694);
                if (age == 200) shot("helm_hud");
                if (age == 330) { o.setCameraType(CameraType.THIRD_PERSON_BACK); }
                if (age == 340) shot("helm_turning");
                if (age == 345) o.setCameraType(CameraType.FIRST_PERSON);
            }
            case "carry" -> {
                if (v == null) return;
                o.setCameraType(CameraType.FIRST_PERSON);
                if (age == 60) { mark = v.pose().toFrame(mc.player.getX(), mc.player.getY(), mc.player.getZ()); maxDev = 0; groundTicks = samples = 0; }
                if (age > 60 && age < 300) {
                    Vec3 l = v.pose().toFrame(mc.player.getX(), mc.player.getY(), mc.player.getZ());
                    maxDev = Math.max(maxDev, l.subtract(mark).length());
                    samples++;
                    if (mc.player.onGround()) groundTicks++;
                }
                if (age == 200) shot("deck_underway");
                if (age == 299) {
                    NavalTest.check(maxDev < .2, "client: player standing on the moving, turning deck stays put", maxDev);
                    NavalTest.check(groundTicks / samples > .95, "client: player stays on the ground aboard", groundTicks / samples);
                    NavalTest.check(Math.abs(v.speed()) > .05, "client: vessel was under way during the carry test", v.speed());
                }
            }
            case "walk" -> {
                if (v == null) return;
                if (age == 2 || age == 12) { mc.player.setYRot(v.yawDegrees()); mc.player.setXRot(10); }
                o.keyUp.setDown(age >= 15 && age < 60);
                if (age == 70) {
                    Vec3 l = v.pose().toFrame(mc.player.getX(), mc.player.getY(), mc.player.getZ());
                    NavalTest.check(l.z > -2.4 && l.z < -1.4 && l.y > .95 && l.y < 1.36, "client: walked through the aft door into the engine room (up onto the engine bed), stopped by the engine", l);
                }
                if (age == 72) shot("engine_room");
                Vec3 fl = v.pose().toFrame(mc.player.getX(), mc.player.getY(), mc.player.getZ());
                o.keyDown.setDown((age >= 74 && age < 86 && fl.z > -1.72) || (age >= 142 && age < 175));
                o.keyRight.setDown((age >= 88 && age < 115) || (age >= 122 && age < 140 && fl.x > .12));
                if (age == 120) NavalTest.check(fl.x > -1.45 && fl.x < -.8, "client: deckhouse wall stops the player", fl);
                o.keyLeft.setDown(age >= 122 && age < 140 && fl.x < -.22); // sidestep back to the doorway's centre line
                if (age == 180) {
                    Vec3 l = v.pose().toFrame(mc.player.getX(), mc.player.getY(), mc.player.getZ());
                    NavalTest.check(l.z < -2.5 && Math.abs(l.y - 1.0) < .15, "client: walked back out on deck", l);
                    o.hideGui = true;
                }
                if (age >= 185 && age < 405) {
                    if (age < 260) look(mc, v, 9, 7, -18, 0, 0, -2);
                    else if (age < 330) look(mc, v, 0, 26, -30, 0, 0, -10);
                    else look(mc, v, -6.5, 1.4, 9.5, 0, .5, 4);
                }
                if (age == 250) shot("wake_quarter");
                if (age == 320) shot("wake_high");
                if (age == 395) shot("bow_wave");
                if (age == 405) release(mc);
            }
            case "collide" -> {
                if (age % 40 == 0) NavalTest.log("client collide age {} vessel {} player {}", age, v == null ? "untracked" : v.position(), mc.player.position());
                if (v == null) return;
                o.hideGui = true;
                look(mc, v, 10, 4, 10, 0, 1, 5);
                if (age == 160 || age == 300) shot("collision_" + age);
            }
            case "sink" -> {
                o.hideGui = true;
                if (age == 5) {
                    camera = camera == null ? new ArmorStand(mc.level, 0, 0, 0) : camera;
                    camera.moveTo(38, -55, 48, 140, 18);
                    camera.setYHeadRot(140);
                    camera.setOldPosAndRot();
                    mc.setCameraEntity(camera);
                }
                if (age == 120) shot("sinking");
            }
            case "z1_dock" -> {
                if(v==null) return;
                o.hideGui=true;
                look(mc,v,15-age*.06,10,26-age*.15,-5,3,2);
                if(age==38 || age==94) shot("dock_"+age);
            }
            case "z1_wake" -> {
                if (v == null) return;
                // Keep camera on player through age 76 so LocalPlayer sends carried position Inside the turbine room!
                if (age < 78) { release(mc); o.setCameraType(CameraType.FIRST_PERSON); }
                if (age == 65) shot("z1_interior_engine");
                if (age == 74) {
                    // measured where movement is simulated: the server copy trails by however many ticks the client is behind
                    Vec3 in = v.pose().toFrame(mc.player.getX(), mc.player.getY(), mc.player.getZ());
                    NavalTest.check(Math.abs(in.x - .85) < .45 && in.z > -12.8 && in.z < -7.4 && Math.abs(in.y - 1.1) < .25,
                            "z1: player carried cleanly inside walkable aft turbine room while accelerating (client)", in, v.speed());
                }
                if (age >= 80 && age < 200) {
                    o.hideGui = true;
                    if (age < 118) look(mc, v, 18, 7.5, 22, 0, 3.0, 2);
                    else if (age < 160) look(mc, v, 14, 9.5, -34, 0, .5, -14);
                    else look(mc, v, -11, 3.2, 24, 0, 1.2, 13);
                }
                if (age == 110) shot("z1_overview");
                if (age == 152) shot("z1_wake_quarter");
                if (age == 192) shot("z1_bow_wave");
                if (age == 202) release(mc);
            }
            case "z1_gun_fwd" -> {
                if (v == null) return;
                if (age == 7) {
                    release(mc);
                    o.setCameraType(CameraType.FIRST_PERSON);
                }
                if (age >= 8 && age < 80) {
                    // Request bearing +172 deg (yaw = -172), elev +45 deg (xRot = -45) to verify server arc/elev clamping
                    mc.player.setYRot(v.yawDegrees() - 172f);
                    mc.player.setXRot(-45f);
                }
                if (age == 82) NavalEffects.resetMetrics();
                if (age >= 82 && age < 148) {
                    mc.player.setYRot(v.yawDegrees() - 28f);
                    mc.player.setXRot(-9f);
                }
                if (age == 145) shot("z1_gun_hud");
                if (age == 148) {
                    o.hideGui = true;
                    look(mc, v, 12.5, 4.2, 21.0, 1.5, 2.6, 14.5);
                }
                o.keyAttack.setDown(age >= 150 && age < 153);
                if (age == 150) KeyMapping.click(o.keyAttack.getKey());
                if (age == 152) {
                    shot("z1_gun_broadside_flash");
                    NavalTest.check(v.gunRecoil(0, 0) > .04, "client: barrel hydraulic recoil active after firing", v.gunRecoil(0, 0));
                    NavalTest.check(NavalEffects.activeSmokeCount() >= 8, "client: volumetric smoke billows spawned on fire", NavalEffects.activeSmokeCount());
                    NavalTest.check(NavalEffects.peakRecordedShake() > .2, "client: camera shake triggered aboard firing ship", NavalEffects.peakRecordedShake());
                }
                if (age == 165) shot("z1_gun_broadside_smoke");
                if (age >= 167 && age < 230) {
                    camera = camera == null ? new ArmorStand(mc.level, 0, 0, 0) : camera;
                    camera.moveTo(24, -52, 68, -32, 8);
                    camera.setYHeadRot(-32);
                    camera.setOldPosAndRot();
                    mc.setCameraEntity(camera);
                    if (NavalEffects.activeColumnCount() > 0 && age < 220 && maxDev >= 0) {
                        NavalTest.check(true, "client: 3D water splash column spawned on sea impact", NavalEffects.activeColumnCount());
                        maxDev = -999;
                        samples = age + 5;
                    }
                    if (maxDev == -999 && age == (int) samples) shot("z1_water_column");
                }
                if (age == 231) {
                    if (maxDev >= 0) NavalTest.check(false, "client: 3D water splash column spawned on sea impact");
                    maxDev = 0;
                    release(mc);
                }
            }
            case "z1_gun_aft" -> {
                if (v == null) return;
                if (age == 7) { release(mc); o.setCameraType(CameraType.FIRST_PERSON); }
                if (age >= 8 && age <= 50) {
                    mc.player.setYRot(v.yawDegrees() - 90f); // bearing +90 (port)
                    mc.player.setXRot(-5f);
                } else if (age > 50 && age <= 136) {
                    mc.player.setYRot(v.yawDegrees() + 90f); // bearing -90 (starboard)
                    mc.player.setXRot(-5f);
                } else if (age > 136 && age < 180) {
                    mc.player.setYRot(v.yawDegrees() + 180f); // dead astern toward targetVessel
                    mc.player.setXRot(-1.5f);
                }
                if (age == 180) {
                    o.hideGui = true;
                    camera = camera == null ? new ArmorStand(mc.level, 0, 0, 0) : camera;
                    camera.moveTo(14, -53, -32, 138, 13);
                    camera.setYHeadRot(138);
                    camera.setOldPosAndRot();
                    mc.setCameraEntity(camera);
                }
                o.keyAttack.setDown(age >= 184 && age < 187);
                if (age == 184) KeyMapping.click(o.keyAttack.getKey());
                if (age == 198) shot("z1_hull_impact");
                if (age == 220) {
                    NavalTest.check(NavalEffects.currentShake() < .08, "client: camera shake settles smoothly back to rest", NavalEffects.currentShake());
                    release(mc);
                }
            }
            case "done" -> {
                if (age == 1) release(mc);
                if (age == 60) mc.stop();
            }
            default -> {}
        }
    }
}
