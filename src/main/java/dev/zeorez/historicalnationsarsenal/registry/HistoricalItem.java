package dev.zeorez.historicalnationsarsenal.registry;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;

import java.util.List;

/** Implemented by every item created from a content definition; supplies the shared tooltip. */
public interface HistoricalItem {
    ContentDefinition definition();

    static void appendHistoricalTooltip(ContentDefinition d, List<Component> tooltip) {
        tooltip.add(Component.literal(d.historicalName()).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
        tooltip.add(Component.translatable("hna.tooltip.origin", Component.translatable("hna.country." + d.country()))
                .withStyle(ChatFormatting.DARK_GRAY));
        tooltip.add(Component.translatable("hna.tooltip.introduced", d.availability().introducedText())
                .withStyle(ChatFormatting.DARK_GRAY));
        tooltip.add(Component.translatable(d.descriptionKey()).withStyle(ChatFormatting.DARK_GRAY));
    }
}
