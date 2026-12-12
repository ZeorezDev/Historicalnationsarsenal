package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/** Server → client: data for the profile selection screen. The client decides nothing. */
public record OpenProfileScreenPacket(String nationName, String current, boolean canSelect, List<String> profiles) {
    private static final int MAX_PROFILES = 256;

    public static OpenProfileScreenPacket forPlayer(ServerPlayer player) {
        var nation = HncBridge.playerNation(player.server, player.getUUID());
        String current = nation.flatMap(n -> ProfileService.current(player.server, n.id())).orElse("");
        boolean can = nation.isPresent() && ProfileService.canManage(player.server, nation.get().id(), player.getUUID());
        return new OpenProfileScreenPacket(nation.map(HncBridge.NationRef::name).orElse(""), current, can,
                List.copyOf(ContentRegistry.catalog().countries().keySet()));
    }

    public void encode(FriendlyByteBuf buf) {
        buf.writeUtf(nationName, 128);
        buf.writeUtf(current, 64);
        buf.writeBoolean(canSelect);
        buf.writeVarInt(profiles.size());
        profiles.forEach(p -> buf.writeUtf(p, 64));
    }

    public static OpenProfileScreenPacket decode(FriendlyByteBuf buf) {
        String nation = buf.readUtf(128);
        String current = buf.readUtf(64);
        boolean can = buf.readBoolean();
        int n = Math.min(buf.readVarInt(), MAX_PROFILES);
        List<String> list = new ArrayList<>(n);
        for (int i = 0; i < n; i++) list.add(buf.readUtf(64));
        return new OpenProfileScreenPacket(nation, current, can, list);
    }

    public void handle(Supplier<NetworkEvent.Context> ctx) {
        ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                () -> () -> dev.zeorez.historicalnationsarsenal.client.ClientPacketHandler.openProfileScreen(this)));
        ctx.get().setPacketHandled(true);
    }
}
