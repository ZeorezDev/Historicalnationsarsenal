package dev.zeorez.historicalnationsarsenal.registry;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import net.minecraft.world.item.Item;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** Registers one Forge item per valid item-backed content definition, using its shared behaviour. */
public final class HnaItems {
    private HnaItems() {}

    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, HistoricalNationsArsenal.MODID);
    private static final Map<String, RegistryObject<Item>> BY_ID = new LinkedHashMap<>();

    public static void registerAll(IEventBus modBus) {
        for (ContentDefinition d : ContentRegistry.catalog().sorted()) {
            if (!d.category().itemBacked()) continue;
            if (d.category() == dev.zeorez.historicalnationsarsenal.content.ContentCategory.NAVAL_VEHICLE) {
                var kit = dev.zeorez.historicalnationsarsenal.naval.NavalRegistry.KITS.get(d.id().replaceFirst("_kit$", ""));
                if (kit == null || !kit.getId().getPath().equals(d.id())) throw new IllegalStateException(d.id());
                BY_ID.put(d.id(), kit);
                continue;
            }
            var factory = ItemBehaviors.factory(d.behavior());
            if (factory.isEmpty()) {
                HistoricalNationsArsenal.LOGGER.error("[HNA content] {}: behavior '{}' is not implemented in this version; item not registered",
                        d.id(), d.behavior());
                continue;
            }
            BY_ID.put(d.id(), ITEMS.register(d.id(), () -> factory.get().apply(d)));
        }
        ITEMS.register(modBus);
        HistoricalNationsArsenal.LOGGER.info("[HNA content] {} item(s) queued for registration", BY_ID.size());
    }

    public static Map<String, RegistryObject<Item>> all() { return Collections.unmodifiableMap(BY_ID); }
}
