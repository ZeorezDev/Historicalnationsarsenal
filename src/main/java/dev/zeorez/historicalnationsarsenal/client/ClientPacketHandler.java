package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.network.OpenProfileScreenPacket;
import net.minecraft.client.Minecraft;

/** Client-only packet handling; never loaded on a dedicated server. */
public final class ClientPacketHandler {
    private ClientPacketHandler() {}

    public static void openProfileScreen(OpenProfileScreenPacket packet) {
        Minecraft.getInstance().setScreen(new ProfileSelectionScreen(packet));
    }
}
