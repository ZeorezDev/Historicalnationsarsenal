package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;

import java.util.function.Supplier;

/** Client → server request; fully re-validated against HNC authority on the server. */
public record SelectProfilePacket(String profile) {
    public void encode(FriendlyByteBuf buf) { buf.writeUtf(profile, 64); }

    public static SelectProfilePacket decode(FriendlyByteBuf buf) { return new SelectProfilePacket(buf.readUtf(64)); }

    public void handle(Supplier<NetworkEvent.Context> ctx) {
        ServerPlayer player = ctx.get().getSender();
        ctx.get().enqueueWork(() -> {
            if (player == null) return;
            player.sendSystemMessage(ProfileService.describe(ProfileService.select(player, profile)));
            HnaNetwork.sendTo(player, OpenProfileScreenPacket.forPlayer(player));
        });
        ctx.get().setPacketHandled(true);
    }
}
