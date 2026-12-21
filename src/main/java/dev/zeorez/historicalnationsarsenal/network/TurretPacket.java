package dev.zeorez.historicalnationsarsenal.network;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.network.NetworkEvent;
import java.util.UUID;
import java.util.function.Supplier;

public record TurretPacket(UUID id,float yaw,float pitch,int remaining,int total,int mg,boolean hatch,boolean fired) {
    public void encode(FriendlyByteBuf b) {
        b.writeUUID(id).writeFloat(yaw).writeFloat(pitch).writeShort(remaining).writeShort(total)
                .writeByte(mg).writeBoolean(hatch).writeBoolean(fired);
    }
    public static TurretPacket decode(FriendlyByteBuf b) {
        return new TurretPacket(b.readUUID(),b.readFloat(),b.readFloat(),b.readShort(),b.readShort(),b.readByte(),b.readBoolean(),b.readBoolean());
    }
    public void handle(Supplier<NetworkEvent.Context> ctx) {
        ctx.get().enqueueWork(()->{
            if (ModList.get().isLoaded("mts")) DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                    ()->()->dev.zeorez.historicalnationsarsenal.client.TankVisuals.accept(this));
        });
        ctx.get().setPacketHandled(true);
    }
}
