package dev.zeorez.historicalnationsarsenal.compat.mts;

import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleCommands.Riding;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.BuilderEntityLinkedSeat;
import minecrafttransportsimulator.entities.components.AEntityE_Interactable;
import minecrafttransportsimulator.entities.instances.APart;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import minecrafttransportsimulator.entities.instances.PartSeat;
import minecrafttransportsimulator.mcinterface.IWrapperPlayer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.server.ServerLifecycleHooks;

import java.util.Optional;
import java.util.UUID;

/**
 * Applies {@link VehicleOwnership} to Immersive Vehicles. Loaded only when MTS is installed: from the MTS mixins and
 * from {@link #install()}. Every check runs on the server; the client is never trusted.
 */
public final class MtsVehicles {
    private MtsVehicles() {}

    public static void install() {
        MinecraftForge.EVENT_BUS.addListener(MtsVehicles::onPlayerTick);
        TankMount.install();
        dev.zeorez.historicalnationsarsenal.crew.VehicleServices.install();
    }

    static String definitionId(EntityVehicleF_Physics v) {
        return v.definition.packID + ":" + v.definition.systemName + (v.subDefinition == null ? "" : v.subDefinition.subName);
    }

    /** Called when a vehicle is constructed with a placing player, i.e. placed from its item on the server. */
    public static void onPlaced(EntityVehicleF_Physics vehicle, IWrapperPlayer placer) {
        if (placer == null || vehicle.world.isClient()) return;
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        if (server == null) return;
        VehicleOwnership.get(server).registerPlaced(vehicle.uniqueUUID, placer.getID(), definitionId(vehicle),
                server.overworld().getGameTime());
    }

    /** False when the player may not perform this click on the vehicle; the caller then drops the packet. */
    public static boolean allowInteract(AEntityE_Interactable<?> entity, IWrapperPlayer player, boolean rightClick, boolean leftClick) {
        if (!HnaConfig.VEHICLE_PROTECTION.get() || !rightClick) return true;   // attacks stay under MTS damage rules
        EntityVehicleF_Physics vehicle = entity instanceof EntityVehicleF_Physics v ? v
                : entity instanceof APart p ? p.vehicleOn : null;
        if (vehicle == null) return true;
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        if (server == null) return true;
        var entry = VehicleOwnership.get(server).entry(vehicle.uniqueUUID);
        if (entry.isEmpty()) return true;
        ServerPlayer sp = server.getPlayerList().getPlayer(player.getID());
        if (sp != null && bypass(sp)) return true;
        if (VehicleOwnership.canUse(server, entry.get(), player.getID())) return true;
        if (entity instanceof PartSeat seat && !seat.placementDefinition.isController
                && HnaConfig.VEHICLE_OPEN_PASSENGER_SEATS.get() && !vehicle.lockedVar.isActive) {
            return sp == null || !dev.zeorez.historicalnationsarsenal.crew.Fares.offer(vehicle.uniqueUUID, sp);
        }
        if (sp != null) sp.displayClientMessage(Component.translatable("hna.vehicle.denied",
                VehicleOwnership.ownerName(server, entry.get())).withStyle(ChatFormatting.RED), true);
        return false;
    }

    static boolean bypass(ServerPlayer p) {
        return HnaConfig.VEHICLE_OPERATOR_BYPASS.get() && p.hasPermissions(3);
    }

    public static Optional<Riding> riding(ServerPlayer player) {
        if (player.getVehicle() instanceof BuilderEntityLinkedSeat b && b.entity instanceof PartSeat seat && seat.vehicleOn != null)
            return Optional.of(new Riding(seat.vehicleOn.uniqueUUID, definitionId(seat.vehicleOn), seat.placementDefinition.isController));
        return Optional.empty();
    }

    /** Backstop for seat changes made from inside the vehicle: an unauthorised player is lifted out of a driver's seat. */
    private static void onPlayerTick(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayer sp) || sp.tickCount % 10 != 0) return;
        if (!HnaConfig.VEHICLE_PROTECTION.get() || bypass(sp)) return;
        if (!(sp.getVehicle() instanceof BuilderEntityLinkedSeat b) || !(b.entity instanceof PartSeat seat)
                || seat.vehicleOn == null || !seat.placementDefinition.isController) return;
        var entry = VehicleOwnership.get(sp.server).entry(seat.vehicleOn.uniqueUUID);
        if (entry.isEmpty() || VehicleOwnership.canUse(sp.server, entry.get(), sp.getUUID())) return;
        seat.removeRider();
        sp.displayClientMessage(Component.translatable("hna.vehicle.denied",
                VehicleOwnership.ownerName(sp.server, entry.get())).withStyle(ChatFormatting.RED), true);
    }
}
