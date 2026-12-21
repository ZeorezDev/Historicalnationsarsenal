package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.network.OpenProfileScreenPacket;
import net.minecraft.client.Minecraft;

/** Client-only packet handling; never loaded on a dedicated server. */
public final class ClientPacketHandler {
    private ClientPacketHandler() {}

    public static void technology(dev.zeorez.historicalnationsarsenal.network.TechSnapshot data) {
        Minecraft.getInstance().setScreen(new TechnologyScreen(data));
    }

    public static void vehicleHelp() {
        Minecraft.getInstance().setScreen(new VehicleHelpScreen());
    }

    public static void openProfileScreen(OpenProfileScreenPacket packet) {
        Minecraft.getInstance().setScreen(new ProfileSelectionScreen(packet));
    }
}
