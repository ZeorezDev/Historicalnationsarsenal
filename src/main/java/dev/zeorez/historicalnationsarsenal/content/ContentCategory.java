package dev.zeorez.historicalnationsarsenal.content;

import java.util.Locale;
import java.util.Optional;

/**
 * Every historical content category. Item-backed categories are registered as Forge items through a
 * shared behaviour; vehicle categories are delivered through third-party engines (see compat.*) and
 * loadouts are pure data consumed by the Recruits integration.
 */
public enum ContentCategory {
    UNIFORM(CreativeGroup.CLOTHING, true),
    HELMET(CreativeGroup.CLOTHING, true),
    HAT(CreativeGroup.CLOTHING, true),
    CIVILIAN_CLOTHING(CreativeGroup.CLOTHING, true),
    INDUSTRIAL_CLOTHING(CreativeGroup.CLOTHING, true),
    WEAPON(CreativeGroup.WEAPONS, true),
    EQUIPMENT(CreativeGroup.EQUIPMENT, true),
    MILITARY_LOADOUT(CreativeGroup.NONE, false),
    // Ground vehicles register their factory assembly kit as an item; the vehicle itself lives in the MTS pack.
    GROUND_VEHICLE(CreativeGroup.VEHICLES, true),
    ARMORED_VEHICLE(CreativeGroup.VEHICLES, true),
    AIRCRAFT(CreativeGroup.AVIATION, true),
    NAVAL_VEHICLE(CreativeGroup.VEHICLES, true);

    public enum CreativeGroup { CLOTHING, WEAPONS, EQUIPMENT, AVIATION, VEHICLES, NONE }

    private final CreativeGroup group;
    private final boolean itemBacked;

    ContentCategory(CreativeGroup group, boolean itemBacked) {
        this.group = group;
        this.itemBacked = itemBacked;
    }

    public CreativeGroup group() { return group; }
    /** True when definitions of this category become Forge items registered by this mod. */
    public boolean itemBacked() { return itemBacked; }
    public String id() { return name().toLowerCase(Locale.ROOT); }
    public String translationKey() { return "hna.category." + id(); }

    public static Optional<ContentCategory> byId(String id) {
        if (id == null) return Optional.empty();
        for (ContentCategory c : values()) if (c.id().equals(id.toLowerCase(Locale.ROOT))) return Optional.of(c);
        return Optional.empty();
    }
}
