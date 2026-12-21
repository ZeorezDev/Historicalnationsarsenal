package dev.zeorez.historicalnationsarsenal.network;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.network.NetworkEvent;
import java.util.function.Supplier;

/** Intention only. The client never chooses the vehicle, firing position, angles, damage or ammo. */
public record TriggerPacket(boolean secondary) {
    public void encode(FriendlyByteBuf b) { b.writeBoolean(secondary); }
    public static TriggerPacket decode(FriendlyByteBuf b) { return new TriggerPacket(b.readBoolean()); }
    public void handle(Supplier<NetworkEvent.Context> ctx) {
        var player=ctx.get().getSender();
        if (player!=null) ctx.get().enqueueWork(()->{
            if (player.getVehicle() instanceof dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound.Armed aircraft) {
                if (!secondary) aircraft.trigger(player);
            } else if (ModList.get().isLoaded("mts")) dev.zeorez.historicalnationsarsenal.compat.mts.TankMount.request(player,secondary);
        });
        ctx.get().setPacketHandled(true);
    }
}
