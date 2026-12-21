package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.registry.vehicle.AircraftKit;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.gui.CreativeTabsScreenPage;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.List;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

/** Opt-in client check in the disposable creative flight world. */
@Mod.EventBusSubscriber(modid=Aviation.ID,value=Dist.CLIENT)
public final class AviationTabTest {
    private static int ticks;

    @SubscribeEvent public static void inspect(TickEvent.ClientTickEvent e) throws ReflectiveOperationException {
        if (!Boolean.getBoolean("hna.tabTest") || e.phase!=TickEvent.Phase.END) return;
        Minecraft mc=Minecraft.getInstance();
        if (mc.player==null || mc.level==null) return;
        if (++ticks==75) {
            var screen=new CreativeModeInventoryScreen(mc.player,mc.level.enabledFeatures(),false);
            mc.setScreen(screen);
            var tab=BuiltInRegistries.CREATIVE_MODE_TAB.get(
                    ResourceLocation.fromNamespaceAndPath("historical_nations_arsenal","aviation"));
            if (tab==null || !CreativeModeTabs.tabs().contains(tab)) throw new AssertionError("Missing aviation tab");
            var stacks=tab.getDisplayItems();
            if (stacks.size()!=Airframe.ALL.size() || !(tab.getIconItem().getItem() instanceof AircraftKit))
                throw new AssertionError("Incorrect kit count or icon");
            for (String id:Airframe.ALL.keySet()) {
                var kit=HnaItems.all().get(id).get().getDefaultInstance();
                if (!tab.contains(kit) || !CreativeModeTabs.searchTab().contains(kit)) throw new AssertionError(id);
            }
            var pages=CreativeModeInventoryScreen.class.getDeclaredField("pages");
            pages.setAccessible(true);
            int pageNo=0;
            for (Object entry:(List<?>)pages.get(screen)) {
                ++pageNo;
                var page=(CreativeTabsScreenPage)entry;
                if (page.getVisibleTabs().contains(tab)) {screen.setCurrentPage(page);break;}
            }
            if (!screen.getCurrentPage().getVisibleTabs().contains(tab)) throw new AssertionError("No visible tab");
            var select=CreativeModeInventoryScreen.class.getDeclaredMethod("selectTab",CreativeModeTab.class);
            select.setAccessible(true);
            select.invoke(screen,tab);
            LOGGER.info("[aviation-tab] PASS title={} count={} search=true page={} icon={}",
                    tab.getDisplayName().getString(),stacks.size(),pageNo,tab.getIconItem());
        }
        if (ticks==100) Screenshot.grab(mc.gameDirectory,"aviation-tab.png",mc.getMainRenderTarget(),msg->{});
        if (ticks==135) mc.stop();
    }
}
