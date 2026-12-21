package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.client.armor.GeoArmorModels;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class HnaClientEvents {
    private HnaClientEvents() {}

    @SubscribeEvent
    public static void clientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(dev.zeorez.historicalnationsarsenal.crew.RouteMapLayer::install);
    }

    @SubscribeEvent
    public static void reloadListeners(RegisterClientReloadListenersEvent event) {
        event.registerReloadListener((ResourceManagerReloadListener) rm -> {
            RoundRenderer.clear();
            GeoArmorModels.clear();
            dev.zeorez.historicalnationsarsenal.client.item.GeoItemModels.clear();
            dev.zeorez.historicalnationsarsenal.client.item.BedrockAnimations.clear();
        });
    }

    @SubscribeEvent
    public static void keys(RegisterKeyMappingsEvent event) {
        event.register(dev.zeorez.historicalnationsarsenal.crew.CrewScreen.KEY);
        event.register(HnaClientForgeEvents.RELOAD);
        event.register(HnaClientForgeEvents.MAIN);
        event.register(HnaClientForgeEvents.COAX);
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(dev.zeorez.historicalnationsarsenal.registry.entity.HnaEntities.ROUND.get(),RoundRenderer::new);
        event.registerEntityRenderer(dev.zeorez.historicalnationsarsenal.registry.entity.HnaEntities.EXPLOSIVE.get(),
                ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 1.0f, false));
    }
}
