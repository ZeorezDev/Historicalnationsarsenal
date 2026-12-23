package dev.zeorez.historicalnationsarsenal.registry.vehicle;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

import java.util.List;

/**
 * Factory-built assembly kit for one historical vehicle. Only licensed HNC factories produce it (see
 * industry.ProductionPlan); the Immersive Vehicles bench consumes it to build the vehicle from the separate
 * Historical Nations Arsenal vehicle content pack. The kit itself does nothing when used.
 */
public final class VehicleKitItem extends Item implements HistoricalItem {
    /** Roles whose equipment needs an explanation; each has a hna.vehicle.use.<role> line. */
    private static final java.util.Set<String> WORKING = java.util.Set.of("fuel", "water", "ambulance", "fire", "workshop", "repair", "recovery",
            "tipper", "dumper", "roller", "forklift", "tractor", "crawler", "agri", "plant", "farm", "bus", "taxi", "post", "cold", "towing");
    private final ContentDefinition definition;

    public VehicleKitItem(ContentDefinition definition) {
        super(new Properties().stacksTo(1));
        this.definition = definition;
    }

    @Override public ContentDefinition definition() { return definition; }

    @Override
    public void appendHoverText(ItemStack stack, Level level, List<Component> tooltip, TooltipFlag flag) {
        HistoricalItem.appendHistoricalTooltip(definition, tooltip);
        String mts = definition.gameplay().getString("mts_item", "");
        boolean prototype = "prototype".equals(definition.gameplay().getString("production_status", ""));
        tooltip.add(Component.translatable(prototype ? "hna.tooltip.vehicle_kit.experimental" : "hna.tooltip.vehicle_kit").withStyle(ChatFormatting.GOLD));
        if (!mts.isEmpty())
            tooltip.add(Component.translatable(mts.startsWith("hna_su.") ? "hna.tooltip.vehicle_kit.soviet"
                    : mts.startsWith("hna_gb.") ? "hna.tooltip.vehicle_kit.british" : "hna.tooltip.vehicle_kit.pack").withStyle(ChatFormatting.DARK_GRAY));
        // what the vehicle does and which panel switch does it
        String role = definition.gameplay().getString("role", "");
        if (WORKING.contains(role)) tooltip.add(Component.translatable("hna.vehicle.use." + role).withStyle(ChatFormatting.AQUA));
        tooltip.add(Component.translatable("hna.vehicle.controls").withStyle(ChatFormatting.DARK_AQUA));
    }
}
