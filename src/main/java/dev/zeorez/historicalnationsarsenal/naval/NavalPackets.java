package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.PacketDistributor;

import java.util.function.Supplier;

/** Client intentions for the naval engine. The server validates seat, distance and ownership on every packet. */
public final class NavalPackets {
    private NavalPackets() {}

    /** From the helmsman: telegraph step, rudder held (-1, 0, +1), anchor toggle, horn, depth step (submarines). */
    public record Helm(int vessel, byte telegraph, byte rudder, byte flags, byte depth) {
        public void encode(FriendlyByteBuf b) { b.writeVarInt(vessel); b.writeByte(telegraph); b.writeByte(rudder); b.writeByte(flags); b.writeByte(depth); }
        public static Helm decode(FriendlyByteBuf b) { return new Helm(b.readVarInt(), b.readByte(), b.readByte(), b.readByte(), b.readByte()); }
        public void handle(Supplier<NetworkEvent.Context> ctx) {
            var p = ctx.get().getSender();
            if (p != null) ctx.get().enqueueWork(() -> {
                if (p.level().getEntity(vessel) instanceof NavalVessel v && p.getVehicle() == v
                        && "helm".equals(v.seatKind(p)) && v.mayCommand(p) && !v.flag(NavalVessel.SINKING)) {
                    v.helm(p, telegraph, rudder, (flags & 1) != 0, (flags & 2) != 0);
                    if (depth != 0 && v.spec() != null && v.spec().submarine()) v.setDepthOrder(v.depthOrder() + Integer.signum(depth));
                }
            });
            ctx.get().setPacketHandled(true);
        }
    }

    /** Right-click on station {@code index} of a vessel, found by the client's ray test. */
    public record Station(int vessel, int index) {
        public void encode(FriendlyByteBuf b) { b.writeVarInt(vessel); b.writeVarInt(index); }
        public static Station decode(FriendlyByteBuf b) { return new Station(b.readVarInt(), b.readVarInt()); }
        public void handle(Supplier<NetworkEvent.Context> ctx) {
            var p = ctx.get().getSender();
            if (p != null) ctx.get().enqueueWork(() -> {
                if (p.level().getEntity(vessel) instanceof NavalVessel v && !p.isSpectator()) v.useStation(p, index);
            });
            ctx.get().setPacketHandled(true);
        }
    }

    /** From a gunner: where the mount should be laid (bearing from the bow and elevation, degrees). */
    public record Aim(int vessel, float bearing, float elevation) {
        public void encode(FriendlyByteBuf b) { b.writeVarInt(vessel); b.writeFloat(bearing); b.writeFloat(elevation); }
        public static Aim decode(FriendlyByteBuf b) { return new Aim(b.readVarInt(), b.readFloat(), b.readFloat()); }
        public void handle(Supplier<NetworkEvent.Context> ctx) {
            var p = ctx.get().getSender();
            if (p != null) ctx.get().enqueueWork(() -> {
                if (p.level().getEntity(vessel) instanceof NavalVessel v && p.getVehicle() == v && Float.isFinite(bearing) && Float.isFinite(elevation))
                    v.layGun(p, bearing, elevation);
            });
            ctx.get().setPacketHandled(true);
        }
    }

    /** From a gunner: fire the mount they are seated at. */
    public record Fire(int vessel) {
        public void encode(FriendlyByteBuf b) { b.writeVarInt(vessel); }
        public static Fire decode(FriendlyByteBuf b) { return new Fire(b.readVarInt()); }
        public void handle(Supplier<NetworkEvent.Context> ctx) {
            var p = ctx.get().getSender();
            if (p != null) ctx.get().enqueueWork(() -> {
                if (p.level().getEntity(vessel) instanceof NavalVessel v && p.getVehicle() == v) v.fireGun(p);
            });
            ctx.get().setPacketHandled(true);
        }
    }

    /** To clients near a firing mount: muzzle flash, smoke, recoil, camera shake and the report. */
    public record FxFire(int vessel, byte gun, float bearing, float elevation) {
        public void encode(FriendlyByteBuf b) { b.writeVarInt(vessel); b.writeByte(gun); b.writeFloat(bearing); b.writeFloat(elevation); }
        public static FxFire decode(FriendlyByteBuf b) { return new FxFire(b.readVarInt(), b.readByte(), b.readFloat(), b.readFloat()); }
        public void handle(Supplier<NetworkEvent.Context> ctx) {
            ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () ->
                    dev.zeorez.historicalnationsarsenal.naval.client.NavalEffects.onFire(vessel, gun, bearing, elevation)));
            ctx.get().setPacketHandled(true);
        }
        static void send(ServerLevel level, NavalVessel v, int gun, float bearing, float elevation, NavalGunnery.Kind k) {
            double r = 160 + k.scale * 170;
            HnaNetwork.CHANNEL.send(PacketDistributor.NEAR.with(() -> new PacketDistributor.TargetPoint(v.getX(), v.getY(), v.getZ(), r, level.dimension())),
                    new FxFire(v.getId(), (byte) gun, bearing, elevation));
        }
    }

    /** To clients near a shell's end: water column, hull strike or land burst. */
    public record FxImpact(double x, double y, double z, byte type, byte kind, float dx, float dy, float dz) {
        public static final byte WATER = 0, HULL = 1, LAND = 2;
        public void encode(FriendlyByteBuf b) {
            b.writeDouble(x); b.writeDouble(y); b.writeDouble(z); b.writeByte(type); b.writeByte(kind); b.writeFloat(dx); b.writeFloat(dy); b.writeFloat(dz);
        }
        public static FxImpact decode(FriendlyByteBuf b) {
            return new FxImpact(b.readDouble(), b.readDouble(), b.readDouble(), b.readByte(), b.readByte(), b.readFloat(), b.readFloat(), b.readFloat());
        }
        public void handle(Supplier<NetworkEvent.Context> ctx) {
            ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () ->
                    dev.zeorez.historicalnationsarsenal.naval.client.NavalEffects.onImpact(x, y, z, type, kind, dx, dy, dz)));
            ctx.get().setPacketHandled(true);
        }
        static void send(ServerLevel level, Vec3 at, byte type, NavalGunnery.Kind k, Vec3 v) {
            double r = 128 + k.scale * 120;
            HnaNetwork.CHANNEL.send(PacketDistributor.NEAR.with(() -> new PacketDistributor.TargetPoint(at.x, at.y, at.z, r, level.dimension())),
                    new FxImpact(at.x, at.y, at.z, type, (byte) k.ordinal(), (float) v.x, (float) v.y, (float) v.z));
        }
    }
}
