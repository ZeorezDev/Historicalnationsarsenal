package dev.zeorez.historicalnationsarsenal.content;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/**
 * Declared shared behaviours and the categories each may serve. This list is free of Minecraft
 * classes so it can be used by the offline validator; the Forge item factories that implement the
 * item-backed behaviours are registered in {@code registry.ItemBehaviors}.
 */
public final class BehaviorIds {
    private BehaviorIds() {}

    public static final String CLOTHING = "clothing";
    public static final String FIREARM = "firearm";
    public static final String EQUIPMENT = "equipment";
    public static final String LOADOUT = "loadout";
    public static final String MTS_VEHICLE = "mts_vehicle";
    public static final String IA_AIRCRAFT = "ia_aircraft";
    public static final String NAVAL = "naval";

    private static final Map<String, Set<ContentCategory>> ALLOWED = Map.of(
            CLOTHING, EnumSet.of(ContentCategory.UNIFORM, ContentCategory.HELMET, ContentCategory.HAT,
                    ContentCategory.CIVILIAN_CLOTHING, ContentCategory.INDUSTRIAL_CLOTHING),
            FIREARM, EnumSet.of(ContentCategory.WEAPON),
            EQUIPMENT, EnumSet.of(ContentCategory.EQUIPMENT),
            LOADOUT, EnumSet.of(ContentCategory.MILITARY_LOADOUT),
            MTS_VEHICLE, EnumSet.of(ContentCategory.GROUND_VEHICLE, ContentCategory.ARMORED_VEHICLE),
            IA_AIRCRAFT, EnumSet.of(ContentCategory.AIRCRAFT),
            NAVAL, EnumSet.of(ContentCategory.NAVAL_VEHICLE));

    public static boolean known(String id) { return ALLOWED.containsKey(id); }

    public static boolean allows(String behavior, ContentCategory category) {
        Set<ContentCategory> s = ALLOWED.get(behavior);
        return s != null && s.contains(category);
    }

    public static Set<String> all() { return ALLOWED.keySet(); }
}
