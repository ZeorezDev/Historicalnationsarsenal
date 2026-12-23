package dev.zeorez.historicalnationsarsenal.crew;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmStack;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.*;

@Mod.EventBusSubscriber(modid=MODID)
public final class SyncTrial {
    private static int stage;
    @SubscribeEvent public static void check(TickEvent.ClientTickEvent event) {
        var mc=Minecraft.getInstance();
        if (mc.player==null || mc.level==null || event.phase!=TickEvent.Phase.END || stage>1) return;
        for(var p:mc.level.players()){
            if(p==mc.player)continue;
            var s=p.getMainHandItem();
            if(s.is(HnaItems.all().get(stage==0?"gb_smle":"gb_sten2").get())
                    && FirearmStack.ammo(s)==(stage==0?3:9)
                    && p.getItemBySlot(EquipmentSlot.CHEST).is(HnaItems.all().get(stage==0?"gb_service":"gb_austerity").get())){
                LOGGER.info("GB-SYNC PASS {} {}",stage++,p.getName().getString());
                net.minecraft.client.Screenshot.grab(mc.gameDirectory,mc.getMainRenderTarget(),msg->LOGGER.info(msg.getString()));
            }
        }
    }
}
