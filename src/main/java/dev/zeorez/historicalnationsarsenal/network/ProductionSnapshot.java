package dev.zeorez.historicalnationsarsenal.network;

import com.google.gson.Gson;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;
import java.util.*;
import java.util.function.Supplier;

public record ProductionSnapshot(UUID id, String name, long total, String condition, int powered,
                                 Map<String,String> access, Set<String> bases, Set<String> fittings,
                                 Set<String> paired) {
    private static final Gson JSON = new Gson();
    public void encode(FriendlyByteBuf buf) { buf.writeUtf(JSON.toJson(this),32767); }
    public static ProductionSnapshot decode(FriendlyByteBuf buf) {
        return JSON.fromJson(buf.readUtf(32767),ProductionSnapshot.class);
    }
    public void handle(Supplier<NetworkEvent.Context> ctx) {
        ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                () -> () -> dev.zeorez.historicalnationsarsenal.client.ProductionScreen.open(this)));
        ctx.get().setPacketHandled(true);
    }
}
