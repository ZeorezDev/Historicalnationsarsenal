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
            CreativeModeTab tab=null;
            int kits=0;
            for (String name:List.of("aviation","su_aviation_fighters","su_aviation_bombers","su_aviation_transport",
                    "su_aviation_training","su_aviation_maritime","su_aviation_jets")) {
                var next=BuiltInRegistries.CREATIVE_MODE_TAB.get(ResourceLocation.fromNamespaceAndPath("historical_nations_arsenal",name));
                if (next==null || !CreativeModeTabs.tabs().contains(next)) throw new AssertionError("Missing tab "+name);
                boolean soviet=name.startsWith("su_");
                for (var stack:next.getDisplayItems()) {
                    if (!(stack.getItem() instanceof AircraftKit kit) || !Airframe.ALL.containsKey(kit.definition().id())
                            || kit.definition().id().startsWith("su_")!=soviet) throw new AssertionError(name+" "+stack);
                    if (!CreativeModeTabs.searchTab().contains(stack)) throw new AssertionError("Not searchable "+stack);
                }
                if (!(next.getIconItem().getItem() instanceof AircraftKit)) throw new AssertionError("Icon "+name);
                kits+=next.getDisplayItems().size();
                LOGGER.info("[aviation-tab] {} \"{}\" kits={} icon={}",name,next.getDisplayName().getString(),next.getDisplayItems().size(),next.getIconItem());
                if (name.equals("su_aviation_fighters")) tab=next;
            }
            if (kits!=Airframe.ALL.size()) throw new AssertionError("Every kit must be in exactly one tab: "+kits);
            // release-wide: every Arsenal item, all five Soviet phases included, sits in a visible, named tab and in search
            var listed=new java.util.HashSet<net.minecraft.world.item.Item>();
            int tabs=0,hulls=0;
            for (var t:BuiltInRegistries.CREATIVE_MODE_TAB) {
                var id=BuiltInRegistries.CREATIVE_MODE_TAB.getKey(t);
                if (!id.getNamespace().equals("historical_nations_arsenal") || !CreativeModeTabs.tabs().contains(t)) continue;
                tabs++;
                if (t.getDisplayItems().isEmpty() || t.getDisplayName().getString().startsWith("itemGroup")) throw new AssertionError("Empty or unnamed tab "+id);
                for (var stack:t.getDisplayItems()) {
                    listed.add(stack.getItem());
                    if (stack.getHoverName().getString().contains("historical_nations_arsenal.")) throw new AssertionError("Untranslated "+stack);
                    if (stack.getItem() instanceof dev.zeorez.historicalnationsarsenal.naval.NavalKitItem kit) {
                        hulls++;
                        if (kit.hull().startsWith("su_")!=id.getPath().startsWith("su_naval")) throw new AssertionError(kit.hull()+" in "+id);
                    }
                }
                if (id.getPath().startsWith("su_naval")) LOGGER.info("[aviation-tab] {} \"{}\" {}",id.getPath(),t.getDisplayName().getString(),t.getDisplayItems().size());
            }
            int missing=0,all=0;
            for (var item:BuiltInRegistries.ITEM) {
                var id=BuiltInRegistries.ITEM.getKey(item);
                if (!id.getNamespace().equals("historical_nations_arsenal")) continue;
                all++;
                if (!listed.contains(item)) { missing++; LOGGER.info("[aviation-tab] not in a tab: {}",id.getPath()); if (id.getPath().startsWith("su_")) throw new AssertionError("Not in a tab "+id); }
            }
            if (hulls!=dev.zeorez.historicalnationsarsenal.naval.HullSpec.all().size()) throw new AssertionError("Ship kits "+hulls);
            LOGGER.info("[aviation-tab] PASS all tabs={} items={} ships={} untabbed={}",tabs,all,hulls,missing);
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
            LOGGER.info("[aviation-tab] PASS tabs=7 kits={} search=true page={}",kits,pageNo);
        }
        if (ticks==100) Screenshot.grab(mc.gameDirectory,"aviation-tab.png",mc.getMainRenderTarget(),msg->{});
        if (ticks==135) mc.stop();
    }
}
