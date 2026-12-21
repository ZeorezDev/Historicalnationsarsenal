package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.technology.LicenseBook;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;
import java.util.*;
import java.util.function.Supplier;

public record TechRequest(String action, UUID target, String item, int price, int days, boolean revocable) {
    private static final Map<ServerPlayer, Integer> LAST = new WeakHashMap<>();

    public static TechRequest open() { return new TechRequest("open", new UUID(0,0), "", 0,0,false); }

    public void encode(FriendlyByteBuf b) {
        b.writeUtf(action, 12).writeUUID(target).writeUtf(item, 128).writeInt(price).writeInt(days).writeBoolean(revocable);
    }
    public static TechRequest decode(FriendlyByteBuf b) {
        return new TechRequest(b.readUtf(12), b.readUUID(), b.readUtf(128), b.readInt(), b.readInt(), b.readBoolean());
    }
    public void handle(Supplier<NetworkEvent.Context> ctx) {
        var p = ctx.get().getSender();
        ctx.get().enqueueWork(() -> {
            if (p == null || p.isRemoved()) return;
            int tick = p.server.getTickCount();
            if (tick - LAST.getOrDefault(p, -10) < 4) return;
            LAST.put(p, tick);
            String result = action.equals("open") ? "" :
                    LicenseBook.get(p.server).act(p, action, target, item, price, days, revocable) ? "success" : "denied";
            TechSnapshot.send(p, result);
        });
        ctx.get().setPacketHandled(true);
    }
}
