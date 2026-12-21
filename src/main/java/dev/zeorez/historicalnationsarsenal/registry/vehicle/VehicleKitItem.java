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
        tooltip.add(Component.translatable("hna.tooltip.vehicle_kit").withStyle(ChatFormatting.GOLD));
        if (!mts.isEmpty())
            tooltip.add(Component.translatable("hna.tooltip.vehicle_kit.pack").withStyle(ChatFormatting.DARK_GRAY));
    }
}
