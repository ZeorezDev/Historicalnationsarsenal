package dev.zeorez.historicalnationsarsenal.dev;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.BuilderEntityExisting;
import mcinterface1201.WrapperEntity;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import minecrafttransportsimulator.entities.instances.PartInteractable;
import minecrafttransportsimulator.entities.instances.PartSeat;
import minecrafttransportsimulator.mcinterface.IWrapperPlayer;
import minecrafttransportsimulator.packets.instances.PacketEntityInteract;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import java.lang.reflect.Field;
import java.util.UUID;

/**
 * Development test of vehicle ownership (-PhnaOwnerTest with -PhnaVehicleTest). Runs MTS's real interaction packet
 * handler, so the result shows whether the mixin is applied, and logs every step as PASS or FAIL.
 */
final class DevVehicleOwnerTest {
    private DevVehicleOwnerTest() {}

    private static EntityVehicleF_Physics vehicle;
    private static PartSeat driver, passenger;
    private static PartInteractable crate;
    private static final UUID STRANGER = UUID.fromString("00000000-0000-4000-8000-00000000beef");

    static void tick(MinecraftServer server, int t) {
        try { step(server, t); }
        catch (Exception e) { HistoricalNationsArsenal.LOGGER.error("[HNA owner] FAIL exception", e); }
    }

    private static void log(String what, boolean pass) {
        HistoricalNationsArsenal.LOGGER.info("[HNA owner] {} {}", pass ? "PASS" : "FAIL", what);
    }

    private static boolean click(Object part, IWrapperPlayer p) {
        var e = (minecrafttransportsimulator.entities.components.AEntityE_Interactable<?>) part;
        var box = e.collisionBoxes.isEmpty() ? e.boundingBox : e.collisionBoxes.iterator().next();
        new PacketEntityInteract(e, p, box, false, true).handle(e.world, e, p);
        return true;
    }

    private static void step(MinecraftServer server, int t) throws ReflectiveOperationException {
        if (t > 110 || server.getPlayerList().getPlayers().isEmpty()) return;
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        IWrapperPlayer wp = (IWrapperPlayer) WrapperEntity.getWrapperFor(player);
        var reg = VehicleOwnership.get(server);
        switch (t) {
            case 20 -> {
                Field f = BuilderEntityExisting.class.getDeclaredField("entity");
                f.setAccessible(true);
                for (Entity en : player.serverLevel().getAllEntities())
                    if (en instanceof BuilderEntityExisting b && f.get(b) instanceof EntityVehicleF_Physics v) { vehicle = v; break; }
                if (vehicle == null) { log("vehicle found", false); return; }
                for (Object o : vehicle.allParts) {
                    if (o instanceof PartSeat s) { if (s.placementDefinition.isController) driver = s; else if (passenger == null) passenger = s; }
                    if (o instanceof PartInteractable c && crate == null) crate = c;
                }
                var e = reg.entry(vehicle.uniqueUUID);
                log("placed vehicle registered to placing player (" + e.map(x -> x.kind() + " " + x.vehicle()).orElse("none") + ")",
                        e.isPresent() && e.get().owner().equals(player.getUUID()) && e.get().kind() == VehicleOwnership.Kind.PRIVATE);
                log("parts found: driver=" + (driver != null) + " passenger=" + (passenger != null) + " crate=" + (crate != null), driver != null);
                HnaConfig.VEHICLE_OPERATOR_BYPASS.set(false);
                reg.put(vehicle.uniqueUUID, e.get().withOwner(VehicleOwnership.Kind.PRIVATE, STRANGER));
            }
            case 30 -> { click(driver, wp); log("stranger's driver seat refused through the MTS packet", driver.rider == null); }
            case 40 -> {
                if (passenger == null) return;
                click(passenger, wp);
                log("passenger seat open to others", passenger.rider != null && passenger.rider.getID().equals(player.getUUID()));
            }
            case 50 -> {
                if (passenger != null && passenger.rider != null) passenger.removeRider();
                driver.setRider(wp, true);   // as if the player switched seats from inside
            }
            case 80 -> log("tick guard lifted unauthorised player out of the driver's seat", driver.rider == null);
            case 90 -> {
                var e = reg.entry(vehicle.uniqueUUID).get();
                var drivers = new java.util.LinkedHashSet<>(e.drivers());
                drivers.add(player.getUUID());
                reg.put(vehicle.uniqueUUID, new VehicleOwnership.Entry(e.kind(), e.owner(), drivers, e.vehicle(), e.registered()));
                click(driver, wp);
                log("authorised driver may take the driver's seat through the MTS packet",
                        driver.rider != null && driver.rider.getID().equals(player.getUUID()));
            }
            case 110 -> {
                log("authorised driver still seated after tick guard", driver.rider != null);
                if (driver.rider != null) driver.removeRider();
                HnaConfig.VEHICLE_OPERATOR_BYPASS.set(true);
                reg.put(vehicle.uniqueUUID, reg.entry(vehicle.uniqueUUID).get().withOwner(VehicleOwnership.Kind.PRIVATE, player.getUUID()));
                dev.zeorez.historicalnationsarsenal.network.HnaNetwork.sendTo(player,
                        new dev.zeorez.historicalnationsarsenal.network.OpenVehicleHelpPacket());
                HistoricalNationsArsenal.LOGGER.info("[HNA owner] done");
            }
            default -> {}
        }
    }
}
