package dev.zeorez.historicalnationsarsenal.dev;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import mcinterface1201.BuilderEntityExisting;
import mcinterface1201.WrapperEntity;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import minecrafttransportsimulator.entities.instances.PartEngine;
import minecrafttransportsimulator.entities.instances.PartSeat;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import java.lang.reflect.Field;

/**
 * Development driving test (see {@link DevVehicleTest}). Uses only the inputs a driver has: the controller seat,
 * engine start, throttle, steering, brake and parking brake. Never loaded unless -Dhna.vehicledrive=true.
 */
final class DevVehicleDrive {
    private DevVehicleDrive() {}

    private static EntityVehicleF_Physics vehicle;
    private static double startX, startZ;

    static void tick(MinecraftServer server, int t) {
        try {
            if (t == 40) seat(server);
            if (vehicle == null) return;
            if (t == 60) {
                vehicle.parkingBrakeVar.setTo(0, true);
                for (Object o : vehicle.engines) dev.zeorez.historicalnationsarsenal.crew.VehicleServices.start((PartEngine)o);
            }
            if (t == 140) for (Object o : vehicle.engines) ((PartEngine) o).shiftUp();
            if (t >= 150 && t < 420) { vehicle.throttleVar.setTo(1.0, true); vehicle.brakeVar.setTo(0, true); }
            if (t >= 300 && t < 360) vehicle.rudderInputVar.setTo(20, true);      // steer for 3 s
            if (t == 360) vehicle.rudderInputVar.setTo(0, true);
            if (t >= 420) { vehicle.throttleVar.setTo(0, true); vehicle.brakeVar.setTo(1.0, true); }
            if (t == 520) { vehicle.brakeVar.setTo(0, true); vehicle.parkingBrakeVar.setTo(1, true); }
            if (t % 20 == 0 && t >= 60 && t <= 540) {
                PartEngine e = vehicle.engines.isEmpty() ? null : (PartEngine) vehicle.engines.get(0);
                HistoricalNationsArsenal.LOGGER.info(String.format(java.util.Locale.ROOT,
                        "[HNA drive] t=%d pos=(%.2f, %.2f, %.2f) moved=%.2f m speed=%.2f m/s indicated=%.1f engine running=%s rpm=%.0f gear=%.0f throttle=%.2f rudder=%.1f",
                        t, vehicle.position.x, vehicle.position.y, vehicle.position.z,
                        Math.hypot(vehicle.position.x - startX, vehicle.position.z - startZ), vehicle.velocity * 20,
                        vehicle.indicatedSpeed, e != null && e.running, e == null ? 0 : e.rpm,
                        e == null ? 0 : e.currentGearVar.currentValue, vehicle.throttleVar.currentValue,
                        vehicle.rudderInputVar.currentValue));
                HistoricalNationsArsenal.LOGGER.info(String.format(java.util.Locale.ROOT,
                        "[HNA drive]   p_brake=%s brake=%.2f grounded=%d motion=(%.3f, %.3f, %.3f) engineForce=%s wheelFriction=%s lowestWheel=%s",
                        vehicle.parkingBrakeVar.isActive, vehicle.brakeVar.currentValue,
                        vehicle.groundDeviceCollective.groundedGroundDevices.size(), vehicle.motion.x, vehicle.motion.y,
                        vehicle.motion.z, field(e, "engineForceValue"), field(e, "wheelFriction"), field(e, "lowestWheelVelocity")));
            }
        } catch (Throwable ex) {
            HistoricalNationsArsenal.LOGGER.error("[HNA drive] failed at t={}", t, ex);
            vehicle = null;
        }
    }

    private static Object field(Object o, String name) {
        if (o == null) return null;
        try {
            Field f = o.getClass().getDeclaredField(name);
            f.setAccessible(true);
            return f.get(o);
        } catch (ReflectiveOperationException e) {
            return "?";
        }
    }

    private static void seat(MinecraftServer server) throws ReflectiveOperationException {
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        Field f = BuilderEntityExisting.class.getDeclaredField("entity");
        f.setAccessible(true);
        for (Entity e : player.serverLevel().getAllEntities()) {
            if (!(e instanceof BuilderEntityExisting b) || !(f.get(b) instanceof EntityVehicleF_Physics v)) continue;
            vehicle = v;
            startX = v.position.x;
            startZ = v.position.z;
            for (Object o : v.allParts) {
                minecrafttransportsimulator.entities.instances.APart ap = (minecrafttransportsimulator.entities.instances.APart) o;
                HistoricalNationsArsenal.LOGGER.info("[HNA drive] part {} at {}", ap.definition.packID + ":" + ap.definition.systemName, ap.placementDefinition.pos);
            }
            for (Object o : v.allParts) {
                if (o instanceof PartSeat s && s.placementDefinition.isController) {
                    boolean ok = s.setRider(WrapperEntity.getWrapperFor(player), true);
                    HistoricalNationsArsenal.LOGGER.info("[HNA drive] seated driver: {}", ok);
                    return;
                }
            }
            HistoricalNationsArsenal.LOGGER.warn("[HNA drive] vehicle has no controller seat");
            return;
        }
        HistoricalNationsArsenal.LOGGER.warn("[HNA drive] no vehicle found");
    }
}
