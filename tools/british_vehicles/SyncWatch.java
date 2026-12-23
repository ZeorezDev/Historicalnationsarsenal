package dev.zeorez.historicalnationsarsenal.qa;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.crew.DevFleetTrial;
import mcinterface1201.WrapperWorld;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.io.*;
import java.util.Locale;

/** A watching client of the multiplayer trial: writes what this client shows of every vehicle, in the server's line format. */
@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID,bus=Mod.EventBusSubscriber.Bus.FORGE,value=Dist.CLIENT)
public final class SyncWatch {
    private static PrintWriter out;
    private static int shots,t;
    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e)throws IOException{
        var mc=Minecraft.getInstance();
        if(e.phase!=TickEvent.Phase.END||mc.level==null||mc.player==null)return;
        if(out==null)out=new PrintWriter(new FileWriter("sync-client.txt"),true);
        var all=WrapperWorld.getWrapperFor(mc.level).getEntitiesOfType(EntityVehicleF_Physics.class);
        if(all.isEmpty())return;
        for(var v:all)if(v.isValid)out.print(DevFleetTrial.line(mc.level,v));
        out.printf(Locale.ROOT,"P %d %s %.3f %.3f %.3f %b%n",mc.level.getGameTime(),mc.player.getScoreboardName(),mc.player.getX(),mc.player.getY(),mc.player.getZ(),mc.player.isPassenger());
        if(++t%100==0&&shots<14){net.minecraft.client.Screenshot.grab(mc.gameDirectory,"sync_"+shots+++".png",mc.getMainRenderTarget(),c->{});}
    }
}
