package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.Optional;

public final class HnaNetwork {
    private HnaNetwork() {}

    private static final String PROTOCOL = "10";
    public static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
            ResourceLocation.fromNamespaceAndPath(HistoricalNationsArsenal.MODID, "main"), () -> PROTOCOL, PROTOCOL::equals, PROTOCOL::equals);

    public static void init() {
        int id = 0;
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.crew.Console.Input.class,
                dev.zeorez.historicalnationsarsenal.crew.Console.Input::encode,dev.zeorez.historicalnationsarsenal.crew.Console.Input::decode,
                dev.zeorez.historicalnationsarsenal.crew.Console.Input::handle,Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.crew.Console.View.class,
                dev.zeorez.historicalnationsarsenal.crew.Console.View::encode,dev.zeorez.historicalnationsarsenal.crew.Console.View::decode,
                dev.zeorez.historicalnationsarsenal.crew.Console.View::handle,Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(id++, TriggerPacket.class, TriggerPacket::encode, TriggerPacket::decode, TriggerPacket::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, TurretPacket.class, TurretPacket::encode, TurretPacket::decode, TurretPacket::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(id++, ProductionRequest.class, ProductionRequest::encode, ProductionRequest::decode,
                ProductionRequest::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, ProductionSnapshot.class, ProductionSnapshot::encode, ProductionSnapshot::decode,
                ProductionSnapshot::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(id++, TechRequest.class, TechRequest::encode, TechRequest::decode,
                TechRequest::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, TechSnapshot.class, TechSnapshot::encode, TechSnapshot::decode,
                TechSnapshot::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(id++, OpenProfileScreenPacket.class, OpenProfileScreenPacket::encode, OpenProfileScreenPacket::decode,
                OpenProfileScreenPacket::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(id++, SelectProfilePacket.class, SelectProfilePacket::encode, SelectProfilePacket::decode,
                SelectProfilePacket::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, ReloadPacket.class, ReloadPacket::encode, ReloadPacket::decode,
                ReloadPacket::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, OpenVehicleHelpPacket.class, OpenVehicleHelpPacket::encode, OpenVehicleHelpPacket::decode,
                OpenVehicleHelpPacket::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        // 0.10.0 naval engine (protocol 9)
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Helm.class,
                dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Helm::encode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Helm::decode,
                dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Helm::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Station.class,
                dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Station::encode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Station::decode,
                dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Station::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Aim.class, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Aim::encode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Aim::decode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Aim::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Fire.class, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Fire::encode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Fire::decode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.Fire::handle, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxFire.class, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxFire::encode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxFire::decode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxFire::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(id++, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxImpact.class, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxImpact::encode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxImpact::decode, dev.zeorez.historicalnationsarsenal.naval.NavalPackets.FxImpact::handle, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }

    public static void sendToServer(Object packet) { CHANNEL.sendToServer(packet); }

    public static void sendTo(ServerPlayer player, Object packet) {
        CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), packet);
    }
}
