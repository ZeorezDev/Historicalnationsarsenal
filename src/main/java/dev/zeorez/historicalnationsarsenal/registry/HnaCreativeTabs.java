package dev.zeorez.historicalnationsarsenal.registry;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.content.ContentCategory;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * One creative tab per content group (clothing, weapons, equipment), registered only when the
 * group has at least one active item. Items are ordered by country, category, introduction date.
 * Retired items stay registered for existing worlds but are hidden from creative tabs.
 */
public final class HnaCreativeTabs {
    private HnaCreativeTabs() {}

    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, HistoricalNationsArsenal.MODID);

    public static void registerAll(IEventBus modBus) {
        for (ContentCategory.CreativeGroup group : ContentCategory.CreativeGroup.values()) {
            if (group == ContentCategory.CreativeGroup.NONE || group == ContentCategory.CreativeGroup.VEHICLES) continue;
            List<String> ids = new ArrayList<>();
            for (ContentDefinition d : ContentRegistry.catalog().sorted())
                if (d.category().group() == group && !d.retired() && HnaItems.all().containsKey(d.id())) ids.add(d.id());
            if (ids.isEmpty()) continue;
            String name = group.name().toLowerCase(Locale.ROOT);
            TABS.register(name, () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup." + HistoricalNationsArsenal.MODID + "." + name))
                    .icon(() -> new ItemStack(HnaItems.all().get(ids.get(0)).get()))
                    .displayItems((params, out) -> ids.forEach(id -> out.accept(HnaItems.all().get(id).get())))
                    .build());
        }
        TABS.register(modBus);
    }
}
