package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmLogic;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraftforge.network.NetworkEvent;

import java.util.function.Supplier;

/** Client asks to reload the held weapon; the server decides whether that is possible. */
public record ReloadPacket() {
    public static void encode(ReloadPacket p, FriendlyByteBuf buf) {}
    public static ReloadPacket decode(FriendlyByteBuf buf) { return new ReloadPacket(); }

    public static void handle(ReloadPacket p, Supplier<NetworkEvent.Context> ctx) {
        ctx.get().enqueueWork(() -> {
            ServerPlayer sp = ctx.get().getSender();
            if (sp == null) return;
            for (InteractionHand hand : InteractionHand.values()) {
                var stack = sp.getItemInHand(hand);
                if (stack.getItem() instanceof FirearmItem f) { FirearmLogic.startReload(sp, stack, f); return; }
            }
        });
        ctx.get().setPacketHandled(true);
    }
}
