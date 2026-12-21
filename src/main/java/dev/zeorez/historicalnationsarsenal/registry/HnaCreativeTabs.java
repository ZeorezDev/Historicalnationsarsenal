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
 * One creative tab per visible content group, registered only when the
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
                if (!d.country().equals("soviet_union") && d.category().group() == group && !d.retired() && HnaItems.all().containsKey(d.id())) ids.add(d.id());
            if (ids.isEmpty()) continue;
            String name = group.name().toLowerCase(Locale.ROOT);
            TABS.register(name, () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup." + HistoricalNationsArsenal.MODID + "." + name))
                    .icon(() -> new ItemStack(HnaItems.all().get(ids.get(0)).get()))
                    .displayItems((params, out) -> ids.forEach(id -> out.accept(HnaItems.all().get(id).get())))
                    .build());
        }
        soviet("weapons", "su_mosin30", ContentCategory.WEAPON);
        soviet("uniforms", "su_gym43", ContentCategory.UNIFORM, ContentCategory.HELMET, ContentCategory.HAT);
        soviet("equipment", "su_meshok", ContentCategory.EQUIPMENT);
        soviet("civilian", "su_worker_cap", ContentCategory.CIVILIAN_CLOTHING, ContentCategory.INDUSTRIAL_CLOTHING);
        sovietVehicles("civilian", "su_gaz_m1");
        sovietVehicles("military", "su_zis_5");
        sovietVehicles("industrial", "su_stz_3");
        TABS.register(modBus);
    }

    /**
     * Soviet ground vehicles (0.12.0) by their gameplay.subtab: the assembly kit, followed by the finished
     * Immersive Vehicles item when the hna_su pack is installed, so creative players see both.
     */
    private static void sovietVehicles(String subtab, String icon) {
        var ids = ContentRegistry.catalog().sorted().stream()
                .filter(d -> d.country().equals("soviet_union") && !d.retired() && d.category() == ContentCategory.GROUND_VEHICLE
                        && subtab.equals(d.gameplay().getString("subtab", "")))
                .toList();
        String name = "su_vehicles_" + subtab;
        TABS.register(name, () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + HistoricalNationsArsenal.MODID + "." + name))
                .icon(() -> new ItemStack(HnaItems.all().get(icon).get()))
                .displayItems((params, out) -> ids.forEach(d -> {
                    out.accept(HnaItems.all().get(d.id()).get());
                    var mts = net.minecraftforge.registries.ForgeRegistries.ITEMS.getValue(
                            new net.minecraft.resources.ResourceLocation("mts", d.gameplay().getString("mts_item", "")));
                    if (mts != null && mts != net.minecraft.world.item.Items.AIR) out.accept(mts);
                }))
                .build());
    }

    private static void soviet(String name, String icon, ContentCategory... categories) {
        var accepted = java.util.Set.of(categories);
        var ids = ContentRegistry.catalog().sorted().stream()
                .filter(d -> d.country().equals("soviet_union") && !d.retired() && accepted.contains(d.category()))
                .map(ContentDefinition::id).toList();
        TABS.register("su_" + name, () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + HistoricalNationsArsenal.MODID + ".su_" + name))
                .icon(() -> new ItemStack(HnaItems.all().get(icon).get()))
                .displayItems((params, out) -> ids.forEach(id -> out.accept(HnaItems.all().get(id).get())))
                .build());
    }
}
