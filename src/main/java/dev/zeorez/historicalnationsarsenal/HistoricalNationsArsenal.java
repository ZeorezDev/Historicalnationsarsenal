package dev.zeorez.historicalnationsarsenal;

import com.mojang.logging.LogUtils;
import dev.zeorez.historicalnationsarsenal.command.HnaCommands;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import dev.zeorez.historicalnationsarsenal.registry.HnaCreativeTabs;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.registry.ItemBehaviors;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;

/**
 * Historical Nations Arsenal: historical equipment content for the Hearts of Steel server.
 * Historical Nations Core remains the only geopolitical authority; this mod adds equipment only.
 */
@Mod(HistoricalNationsArsenal.MODID)
public final class HistoricalNationsArsenal {
    public static final String MODID = "historical_nations_arsenal";
    public static final Logger LOGGER = LogUtils.getLogger();

    public HistoricalNationsArsenal() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, HnaConfig.SERVER_SPEC);

        ContentRegistry.loadBundled();
        ItemBehaviors.bootstrap();
        HnaItems.registerAll(modBus);
        dev.zeorez.historicalnationsarsenal.registry.HnaSounds.register(modBus);
        dev.zeorez.historicalnationsarsenal.registry.entity.HnaEntities.register(modBus);
        HnaCreativeTabs.registerAll(modBus);
        HnaNetwork.init();

        MinecraftForge.EVENT_BUS.addListener(HnaCommands::register);
        MinecraftForge.EVENT_BUS.addListener(ContentRegistry::onServerAboutToStart);
    }
}
