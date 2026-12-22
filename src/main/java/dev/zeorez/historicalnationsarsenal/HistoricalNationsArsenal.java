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
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, HnaConfig.ARMOUR_CLIENT, "historical_nations_arsenal-armour-client.toml");

        ContentRegistry.loadBundled();
        ItemBehaviors.bootstrap();
        HnaItems.registerAll(modBus);
        dev.zeorez.historicalnationsarsenal.registry.HnaSounds.register(modBus);
        dev.zeorez.historicalnationsarsenal.registry.entity.HnaEntities.register(modBus);
        HnaCreativeTabs.registerAll(modBus);
        dev.zeorez.historicalnationsarsenal.naval.NavalRegistry.register(modBus);
        ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, dev.zeorez.historicalnationsarsenal.naval.NavalConfig.SERVER_SPEC, "historical_nations_arsenal-naval-server.toml");
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, dev.zeorez.historicalnationsarsenal.naval.NavalConfig.CLIENT_SPEC, "historical_nations_arsenal-naval-client.toml");
        ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, dev.zeorez.historicalnationsarsenal.crew.CrewConfig.SPEC,"historical_nations_arsenal-crew-server.toml");
        HnaNetwork.init();
        var mods = net.minecraftforge.fml.ModList.get();
        if (mods.isLoaded("historical_nations") && mods.getModContainerById("create")
                .map(m -> m.getModInfo().getVersion().toString().matches("6\\.0\\.8(?:[-+].*)?")).orElse(false)) {
            dev.zeorez.historicalnationsarsenal.industry.FactoryLine.install();
        }

        if (mods.isLoaded("mts")) dev.zeorez.historicalnationsarsenal.compat.mts.MtsVehicles.install();
        MinecraftForge.EVENT_BUS.addListener(HnaCommands::register);
        MinecraftForge.EVENT_BUS.addListener(dev.zeorez.historicalnationsarsenal.naval.NavalCommands::register);
        dev.zeorez.historicalnationsarsenal.naval.NavalFleet.install();
        MinecraftForge.EVENT_BUS.addListener(ContentRegistry::onServerAboutToStart);
    }
}
