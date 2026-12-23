package dev.zeorez.historicalnationsarsenal.registry.equipment;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

/**
 * Digging tools (entrenching tool, mining pick, axe). Vanilla tool behaviour, so block breaking goes
 * through the normal break events and every territory protection applies.
 */
public final class EquipmentTools {
    private EquipmentTools() {}

    public static Item create(ContentDefinition def) {
        String fn = def.gameplay().getString("function", "passive").toLowerCase(Locale.ROOT);
        float speed = (float) def.gameplay().getDouble("attack_speed", -3.0);
        return switch (fn) {
            case "shovel" -> new Shovel(def, DefinitionTier.of(def), speed);
            case "pickaxe" -> new Pickaxe(def, DefinitionTier.of(def), speed);
            case "bayonet" -> new Bayonet(def, DefinitionTier.of(def), speed);
            case "axe" -> new Axe(def, DefinitionTier.of(def), speed);
            default -> new EquipmentItem(def);
        };
    }

    static void tooltip(ContentDefinition d, String fn, List<Component> t) {
        t.add(Component.translatable("hna.equipment.function." + fn).withStyle(ChatFormatting.GOLD));
        HistoricalItem.appendHistoricalTooltip(d, t);
    }

    static final class Shovel extends ShovelItem implements HistoricalItem {
        private final ContentDefinition d;
        Shovel(ContentDefinition d, Tier t, float speed) { super(t, 1.5f, speed, new Properties()); this.d = d; }
        @Override public ContentDefinition definition() { return d; }
        @Override public void appendHoverText(ItemStack s, Level l, List<Component> t, TooltipFlag f) { tooltip(d, "shovel", t); }
        @Override public void initializeClient(Consumer<IClientItemExtensions> c) { c.accept(dev.zeorez.historicalnationsarsenal.client.item.ClientItems.plain()); }
    }

    static final class Pickaxe extends PickaxeItem implements HistoricalItem {
        private final ContentDefinition d;
        Pickaxe(ContentDefinition d, Tier t, float speed) { super(t, 1, speed, new Properties()); this.d = d; }
        @Override public ContentDefinition definition() { return d; }
        @Override public void appendHoverText(ItemStack s, Level l, List<Component> t, TooltipFlag f) { tooltip(d, "pickaxe", t); }
        @Override public void initializeClient(Consumer<IClientItemExtensions> c) { c.accept(dev.zeorez.historicalnationsarsenal.client.item.ClientItems.plain()); }
    }

    static final class Bayonet extends SwordItem implements HistoricalItem {
        private final ContentDefinition d;
        Bayonet(ContentDefinition d, Tier tier, float speed) { super(tier, 2, speed, new Properties()); this.d = d; }
        @Override public ContentDefinition definition() { return d; }
        @Override public void appendHoverText(ItemStack s, Level l, List<Component> t, TooltipFlag f) { tooltip(d, "bayonet", t); }
        @Override public void initializeClient(Consumer<IClientItemExtensions> c) { c.accept(dev.zeorez.historicalnationsarsenal.client.item.ClientItems.plain()); }
    }

    static final class Axe extends AxeItem implements HistoricalItem {
        private final ContentDefinition d;
        Axe(ContentDefinition d, Tier t, float speed) { super(t, 5.0f, speed, new Properties()); this.d = d; }
        @Override public ContentDefinition definition() { return d; }
        @Override public void appendHoverText(ItemStack s, Level l, List<Component> t, TooltipFlag f) { tooltip(d, "axe", t); }
        @Override public void initializeClient(Consumer<IClientItemExtensions> c) { c.accept(dev.zeorez.historicalnationsarsenal.client.item.ClientItems.plain()); }
    }
}
