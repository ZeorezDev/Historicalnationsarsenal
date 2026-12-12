package dev.zeorez.historicalnationsarsenal.loadout;

import com.google.gson.JsonElement;
import dev.zeorez.historicalnationsarsenal.content.BehaviorIds;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import net.minecraft.world.entity.EquipmentSlot;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Read-only view of a {@code military_loadout} definition: which item goes in which slot, and backpack supplies. */
public record Loadout(ContentDefinition definition, String role, Map<EquipmentSlot, String> slots, List<Supply> supplies) {
    public record Supply(String id, int count) {}

    public String id() { return definition.id(); }
    public String nameKey() { return "hna.loadout." + definition.id(); }

    public static Optional<Loadout> of(ContentDefinition d) {
        if (d == null || !BehaviorIds.LOADOUT.equals(d.behavior())) return Optional.empty();
        Map<EquipmentSlot, String> slots = new java.util.LinkedHashMap<>();   // head to feet, then hands
        put(d, slots, "head", EquipmentSlot.HEAD);
        put(d, slots, "chest", EquipmentSlot.CHEST);
        put(d, slots, "legs", EquipmentSlot.LEGS);
        put(d, slots, "feet", EquipmentSlot.FEET);
        put(d, slots, "mainhand", EquipmentSlot.MAINHAND);
        put(d, slots, "offhand", EquipmentSlot.OFFHAND);
        List<Supply> supplies = new ArrayList<>();
        JsonElement s = d.gameplay().asMap().get("supplies");
        if (s != null && s.isJsonArray())
            for (JsonElement e : s.getAsJsonArray()) {
                var o = e.getAsJsonObject();
                supplies.add(new Supply(o.get("id").getAsString(), o.has("count") ? o.get("count").getAsInt() : 1));
            }
        return Optional.of(new Loadout(d, d.gameplay().getString("role", "rifleman"), slots, List.copyOf(supplies)));
    }

    public static Optional<Loadout> byId(String id) { return of(ContentRegistry.catalog().definitions().get(id)); }

    public static List<Loadout> all() {
        List<Loadout> out = new ArrayList<>();
        for (ContentDefinition d : ContentRegistry.catalog().definitions().values())
            if (!d.retired()) of(d).ifPresent(out::add);
        return out;
    }

    private static void put(ContentDefinition d, Map<EquipmentSlot, String> m, String key, EquipmentSlot slot) {
        String v = d.gameplay().getString(key, "");
        if (!v.isEmpty()) m.put(slot, v);
    }
}
