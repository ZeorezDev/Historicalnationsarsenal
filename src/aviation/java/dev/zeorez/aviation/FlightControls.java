package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.client.HnaClientForgeEvents;
import dev.zeorez.historicalnationsarsenal.network.*;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid=Aviation.ID,value=Dist.CLIENT)
public final class FlightControls {
    @SubscribeEvent public static void instruments(net.minecraftforge.client.event.RenderGuiEvent.Post event){
        var mc=Minecraft.getInstance();
        if(mc.player==null || mc.screen!=null || mc.options.hideGui || !(mc.player.getVehicle() instanceof Aviation.Storch plane)
                || plane.getControllingPassenger()!=mc.player) return;
        var status=net.minecraft.network.chat.Component.translatable(plane.frame().fixed()?"hna.flight.fixed":
                plane.gear>.95f?"hna.flight.up":plane.gear<.05f?"hna.flight.down":"hna.flight.moving");
        if(plane.frame().armed()) status.append("  |  ").append(net.minecraft.network.chat.Component.translatable(
                plane.reload()>0?"hna.flight.reload":"hna.flight.ammo",plane.getEntityData().get(Aviation.Storch.AMMO)));
        var graphics=event.getGuiGraphics();
        int x=graphics.guiWidth()-mc.font.width(status)-10,y=graphics.guiHeight()-62;
        graphics.fill(x-4,y-3,graphics.guiWidth()-6,y+11,0x950b1720);
        graphics.drawString(mc.font,status,x,y,0xffe4f1eb);
    }

    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent event){
        if(event.phase!=TickEvent.Phase.END) return;
        var mc=Minecraft.getInstance();
        if(mc.screen==null && mc.player!=null && mc.player.getVehicle() instanceof Aviation.Storch plane
                && plane.getControllingPassenger()==mc.player && plane.frame().armed()
                && HnaClientForgeEvents.MAIN.isDown() && mc.player.tickCount%3==0)
            HnaNetwork.sendToServer(new TriggerPacket(false));
    }
}
