package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID,value=Dist.CLIENT)
public final class SovietTabTest {
    private static int ticks;
    @SubscribeEvent
    public static void inspect(TickEvent.ClientTickEvent e) {
        if (!Boolean.getBoolean("hna.inspectSoviet") || e.phase!=TickEvent.Phase.END) return;
        var mc=Minecraft.getInstance();
        if (mc.player==null || mc.level==null) return;
        if (++ticks==995) mc.stop();
        if (ticks!=150) return;
        new CreativeModeInventoryScreen(mc.player,mc.level.enabledFeatures(),false);
        int total=0;
        for (String group:new String[]{"light","medium","heavy","spg","cars","experimental"}) {
            var tab=BuiltInRegistries.CREATIVE_MODE_TAB.get(ResourceLocation.fromNamespaceAndPath(
                    HistoricalNationsArsenal.MODID,"su_vehicles_"+group));
            if (tab==null || !CreativeModeTabs.tabs().contains(tab)) throw new AssertionError(group);
            int entries=0;
            for(var d:ContentRegistry.catalog().sorted()){
                if(!group.equals(d.gameplay().getString("subtab","")) || !d.country().equals("soviet_union") || d.gameplay().getString("mts_item","").isEmpty())continue;
                var kit=HnaItems.all().get(d.id()).get().getDefaultInstance();
                var vehicle=ForgeRegistries.ITEMS.getValue(ResourceLocation.fromNamespaceAndPath("mts",d.gameplay().getString("mts_item","")));
                if(vehicle==null || !tab.contains(kit) || !tab.contains(vehicle.getDefaultInstance())
                        || !CreativeModeTabs.searchTab().contains(kit))throw new AssertionError(d.id());
                entries++;
            }
            if(entries==0 || tab.getDisplayItems().size()!=2*entries)throw new AssertionError(group);
            HistoricalNationsArsenal.LOGGER.info("[armour-tab] {} OK kits={} vehicles={}",tab.getDisplayName().getString(),entries,entries);
            total+=entries;
        }
        if(total!=47)throw new AssertionError(total);
    }
}
