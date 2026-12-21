package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.industry.FactoryLine;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;
import java.util.*;
import java.util.function.Supplier;

public record ProductionRequest(UUID factory) {
    public static final UUID HERE = new UUID(0,0);
    private static final Map<ServerPlayer,Integer> LAST = new WeakHashMap<>();
    public static boolean installed;

    public void encode(FriendlyByteBuf b) { b.writeUUID(factory); }
    public static ProductionRequest decode(FriendlyByteBuf b) { return new ProductionRequest(b.readUUID()); }
    public void handle(Supplier<NetworkEvent.Context> ctx) {
        var player = ctx.get().getSender();
        ctx.get().enqueueWork(() -> {
            if (player != null && !player.isRemoved()) open(player);
        });
        ctx.get().setPacketHandled(true);
    }

    public void open(ServerPlayer player) {
        int now = player.server.getTickCount();
        if (now - LAST.getOrDefault(player, -10) < 5) return;
        LAST.put(player, now);
        if (!installed) {
            player.displayClientMessage(Component.translatable("hna.line.dependencies"), true);
            return;
        }
        var view = FactoryLine.snapshot(player, factory);
        if (view == null) player.displayClientMessage(Component.translatable("hna.line.denied"), true);
        else HnaNetwork.sendTo(player, view);
    }
}
