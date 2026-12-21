package dev.zeorez.historicalnationsarsenal.registry;

import dev.zeorez.historicalnationsarsenal.content.BehaviorIds;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import net.minecraft.world.item.Item;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;

/**
 * Forge item factories for the shared behaviours. One factory serves every definition of its
 * behaviour, so new content needs a JSON definition and assets, never a new Java class.
 * Factories are added by the content versions (clothing: 0.2.0, firearm/equipment: 0.3.0).
 */
public final class ItemBehaviors {
    private ItemBehaviors() {}

    private static final Map<String, Function<ContentDefinition, Item>> FACTORIES = new HashMap<>();

    public static void bootstrap() {
        register(BehaviorIds.CLOTHING, dev.zeorez.historicalnationsarsenal.registry.clothing.ClothingItem::new);
        register(BehaviorIds.FIREARM, dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem::new);
        register(BehaviorIds.EQUIPMENT, dev.zeorez.historicalnationsarsenal.registry.equipment.EquipmentTools::create);
        register(BehaviorIds.IA_AIRCRAFT, dev.zeorez.historicalnationsarsenal.registry.vehicle.AircraftKit::new);
        register(BehaviorIds.MTS_VEHICLE, dev.zeorez.historicalnationsarsenal.registry.vehicle.VehicleKitItem::new);
    }

    public static void register(String behavior, Function<ContentDefinition, Item> factory) {
        if (!BehaviorIds.known(behavior)) throw new IllegalArgumentException("undeclared behavior " + behavior);
        if (FACTORIES.putIfAbsent(behavior, factory) != null) throw new IllegalStateException("duplicate factory " + behavior);
    }

    public static Optional<Function<ContentDefinition, Item>> factory(String behavior) {
        return Optional.ofNullable(FACTORIES.get(behavior));
    }
}
