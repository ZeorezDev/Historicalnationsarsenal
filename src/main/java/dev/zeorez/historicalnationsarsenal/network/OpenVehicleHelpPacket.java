package dev.zeorez.historicalnationsarsenal.network;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;

import java.util.function.Supplier;

/** Server tells the client to open the vehicle help screen (/hna vehicle help). Carries no data. */
public record OpenVehicleHelpPacket() {
    public void encode(FriendlyByteBuf buf) {}

    public static OpenVehicleHelpPacket decode(FriendlyByteBuf buf) { return new OpenVehicleHelpPacket(); }

    public void handle(Supplier<NetworkEvent.Context> ctx) {
        ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                () -> dev.zeorez.historicalnationsarsenal.client.ClientPacketHandler::vehicleHelp));
        ctx.get().setPacketHandled(true);
    }
}
