package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.Set;

/**
 * Checks the abstract gameplay block of firearm and equipment definitions. All values are fictional
 * Minecraft balance numbers; the rules only keep them inside sane game ranges. Free of Minecraft classes
 * so the offline validator can run them.
 */
public final class GameplayRules {
    private GameplayRules() {}

    public static final Set<String> FIREARM_TYPES = Set.of("rifle", "pistol", "smg", "mg", "assault", "launcher", "grenade");
    public static final Set<String> EQUIPMENT_FUNCTIONS = Set.of("binoculars", "canteen", "medical_kit", "storage",
            "field_telephone", "toolkit", "shovel", "pickaxe", "axe", "bayonet", "ammunition", "passive");
    public static final Set<String> SOUND_KEYS = Set.of("shot.rifle", "shot.pistol", "shot.smg", "shot.mg", "shot.assault",
            "shot.launcher", "shot.su_rifle", "shot.su_pistol", "shot.su_smg", "shot.su_mg", "shot.su_assault",
            "shot.gb_pistol", "shot.gb_rifle", "shot.gb_smg", "shot.gb_mg", "shot.gb_launcher", "reload.bolt", "reload.magazine", "reload.belt", "reload.pistol", "empty", "grenade.throw",
            "equipment.binoculars", "equipment.bandage", "equipment.telephone", "equipment.toolkit", "equipment.pack");

    public static void check(String behavior, JsonObject g, String where, ValidationReport r) {
        if (BehaviorIds.FIREARM.equals(behavior)) firearm(g, where, r);
        else if (BehaviorIds.EQUIPMENT.equals(behavior)) equipment(g, where, r);
        else if (BehaviorIds.LOADOUT.equals(behavior)) loadout(g, where, r);
        else if (BehaviorIds.MTS_VEHICLE.equals(behavior)) vehicle(g, where, r);
        else if (BehaviorIds.IA_AIRCRAFT.equals(behavior)) aircraft(g, where, r);
        else if (BehaviorIds.NAVAL.equals(behavior)) naval(g, where, r);
    }

    public static final Set<String> VEHICLE_SECTORS = Set.of("TRANSPORT", "MILITARY");
    /** Soviet vehicle creative tabs including the six armour groups. */
    public static final Set<String> VEHICLE_SUBTABS = Set.of("civilian", "military", "industrial", "light", "medium", "heavy", "spg", "cars", "experimental");
    /** Soviet aviation creative tabs (0.12.0 Phase IV). */
    public static final Set<String> AIRCRAFT_SUBTABS = Set.of("fighters", "bombers", "transport", "training", "maritime", "jets");

    /** Soviet fleet creative tabs (0.12.0 Phase V). */
    public static final Set<String> NAVAL_SUBTABS = Set.of("capital", "destroyers", "submarines", "civilian", "fishing", "experimental");
    public static final Set<String> NAVAL_ORIGINS = Set.of("domestic", "imported", "leased", "transferred", "converted", "unfinished");

    /** Unfinished designs stay prototypes in their own tab; ships of foreign build name their origin country. */
    private static void naval(JsonObject g, String where, ValidationReport r) {
        String sector = str(g, "sector"), subtab = str(g, "subtab"), origin = str(g, "origin"), status = str(g, "production_status");
        if (sector == null || !VEHICLE_SECTORS.contains(sector)) r.error(where, "gameplay.sector must be one of " + VEHICLE_SECTORS);
        if (subtab != null && !NAVAL_SUBTABS.contains(subtab)) r.error(where, "gameplay.subtab must be one of " + NAVAL_SUBTABS);
        if (origin != null) {
            if (!NAVAL_ORIGINS.contains(origin)) r.error(where, "gameplay.origin must be one of " + NAVAL_ORIGINS);
            if (origin.equals("unfinished") != "prototype".equals(status) || origin.equals("unfinished") != "experimental".equals(subtab))
                r.error(where, "unfinished ships, and only they, are prototypes in the experimental tab");
            boolean foreign = Set.of("imported", "leased", "transferred").contains(origin);
            if (foreign != bool(g, "imported") || foreign != (str(g, "origin_country") != null))
                r.error(where, "foreign-built ships need gameplay.imported and gameplay.origin_country");
        }
        for (String k : g.keySet())
            if (!Set.of("sector", "subtab", "origin", "production_status", "imported", "origin_country").contains(k))
                r.error(where, "unknown naval key gameplay." + k);
    }

    private static void aircraft(JsonObject g, String where, ValidationReport r) {
        String sector = str(g, "sector");
        if (sector == null || !VEHICLE_SECTORS.contains(sector)) r.error(where, "gameplay.sector must be one of " + VEHICLE_SECTORS);
        for (String k : new String[]{"length_m", "width_m", "height_m"}) {
            if (!g.has(k)) { r.error(where, "gameplay." + k + " (real 1:1 size in metres) is required"); continue; }
            double v = g.get(k).getAsDouble();
            if (v < 1.0 || v > 70.0) r.error(where, "gameplay." + k + " = " + v + " is outside 1.0-70.0 m");
        }
        range(g, "seats", 1, 40, where, r);
        range(g, "air_damage", 1, 30, where, r);
        range(g, "air_reload", 2, 200, where, r);
        String subtab = str(g, "subtab");
        if (g.has("subtab") && (subtab == null || !AIRCRAFT_SUBTABS.contains(subtab)))
            r.error(where, "gameplay.subtab must be one of " + AIRCRAFT_SUBTABS);
        if (g.has("production_status")) {
            String status = str(g, "production_status");
            if (status == null || !Set.of("prototype", "production", "postwar").contains(status))
                r.error(where, "invalid aircraft production_status");
        }
        if (g.has("imported") && str(g, "origin_country") == null)
            r.error(where, "an imported aircraft needs gameplay.origin_country");
        for (String k : g.keySet())
            if (!Set.of("sector", "length_m", "width_m", "height_m", "seats", "subtab", "role", "imported",
                    "origin_country", "production_status", "air_damage", "air_reload", "seaplane").contains(k))
                r.error(where, "unknown aircraft key gameplay." + k);
    }

    /** Creative groups of the British and Commonwealth ground vehicles (0.13.0). */
    public static final java.util.List<String> BRITISH_VEHICLE_TABS = java.util.List.of("vehicles_cars", "vehicles_utility", "vehicles_trucks",
            "vehicles_dominion", "vehicles_buses", "vehicles_bikes", "vehicles_farm", "vehicles_emergency", "vehicles_trailers");

    /** An assembly kit names the Immersive Vehicles item it builds and the HNC factory sector that makes it. */
    private static void vehicle(JsonObject g, String where, ValidationReport r) {
        String mts = str(g, "mts_item");
        if (mts == null || !mts.matches("[a-z0-9_]+\\.[a-z0-9_]+")) r.error(where, "gameplay.mts_item must be '<packid>.<systemName>'");
        String sector = str(g, "sector");
        if (sector == null || !VEHICLE_SECTORS.contains(sector)) r.error(where, "gameplay.sector must be one of " + VEHICLE_SECTORS);
        for (String k : new String[]{"length_m", "width_m", "height_m"}) {
            if (!g.has(k)) { r.error(where, "gameplay." + k + " (real 1:1 size in metres) is required"); continue; }
            double v = g.get(k).getAsDouble();
            if (v < 0.5 || v > 15) r.error(where, "gameplay." + k + " = " + v + " is not a plausible real vehicle size");
        }
        String subtab = str(g, "subtab");
        if (g.has("subtab") && !VEHICLE_SUBTABS.contains(subtab)) r.error(where, "gameplay.subtab must be one of " + VEHICLE_SUBTABS);
        if (g.has("production_status")) {
            String status = str(g, "production_status");
            if (status == null || !Set.of("prototype", "production", "postwar").contains(status)
                    || "prototype".equals(status) != "experimental".equals(subtab))
                r.error(where, "invalid vehicle production status for creative group");
        }
        if (g.has("imported") && str(g, "origin_country") == null)
            r.error(where, "an imported vehicle needs gameplay.origin_country");
        for (String k : g.keySet())
            if (!Set.of("mts_item", "sector", "length_m", "width_m", "height_m", "seats", "subtab", "role", "imported",
                    "origin_country", "production_status", "british_tab").contains(k))
                r.error(where, "unknown vehicle key gameplay." + k);
        if (g.has("british_tab") && !BRITISH_VEHICLE_TABS.contains(str(g, "british_tab")))
            r.error(where, "gameplay.british_tab must be one of " + BRITISH_VEHICLE_TABS);
    }

    /** Slots a loadout may fill; ids are cross-checked against the catalog in {@link ContentCatalog}. */
    public static final java.util.List<String> LOADOUT_SLOTS = java.util.List.of("head", "chest", "legs", "feet", "mainhand", "offhand");

    private static void loadout(JsonObject g, String where, ValidationReport r) {
        if (str(g, "role") == null) r.error(where, "gameplay.role is required for a loadout");
        boolean any = false;
        for (String slot : LOADOUT_SLOTS) {
            if (!g.has(slot)) continue;
            any = true;
            if (str(g, slot) == null) r.error(where, "gameplay." + slot + " must be a content id");
        }
        if (g.has("supplies")) {
            if (!g.get("supplies").isJsonArray()) { r.error(where, "gameplay.supplies must be an array"); return; }
            for (var e : g.getAsJsonArray("supplies")) {
                if (!e.isJsonObject() || str(e.getAsJsonObject(), "id") == null) { r.error(where, "gameplay.supplies entries need an id"); continue; }
                range(e.getAsJsonObject(), "count", 1, 256, where, r);
                any = true;
            }
        }
        if (!any) r.error(where, "a loadout must fill at least one slot or supply");
        for (String k : g.keySet())
            if (!LOADOUT_SLOTS.contains(k) && !k.equals("role") && !k.equals("supplies") && !k.equals("shared_issue"))
                r.error(where, "unknown loadout key gameplay." + k);
    }

    private static void firearm(JsonObject g, String where, ValidationReport r) {
        String type = str(g, "type");
        if (type == null || !FIREARM_TYPES.contains(type)) { r.error(where, "gameplay.type must be one of " + FIREARM_TYPES); return; }
        boolean thrown = type.equals("grenade");
        boolean single = bool(g, "single_use");
        if (!thrown && !single && (str(g, "ammo") == null)) r.error(where, "gameplay.ammo (an ammunition content id) is required");
        range(g, "damage", 0, 40, where, r);
        range(g, "range", 1, 160, where, r);
        range(g, "interval", 1, 200, where, r);
        range(g, "magazine", 1, 250, where, r);
        range(g, "reload_ticks", 1, 400, where, r);
        range(g, "spread", 0, 30, where, r);
        range(g, "aim_spread", 0, 30, where, r);
        range(g, "recoil", 0, 20, where, r);
        range(g, "power", 0, 4, where, r);
        range(g, "fuse", 1, 200, where, r);
        range(g, "durability", 1, 10000, where, r);
        range(g, "pellets", 1, 12, where, r);
        sound(g, "sound", where, r);
        sound(g, "reload_sound", where, r);
    }

    private static void equipment(JsonObject g, String where, ValidationReport r) {
        String fn = str(g, "function");
        if (fn == null || !EQUIPMENT_FUNCTIONS.contains(fn)) { r.error(where, "gameplay.function must be one of " + EQUIPMENT_FUNCTIONS); return; }
        range(g, "rows", 1, 6, where, r);
        range(g, "heal", 0, 20, where, r);
        range(g, "zoom", 0.05, 1, where, r);
        range(g, "uses", 1, 1000, where, r);
        range(g, "durability", 1, 10000, where, r);
        range(g, "stack", 1, 64, where, r);
        sound(g, "sound", where, r);
    }

    private static void sound(JsonObject g, String key, String where, ValidationReport r) {
        String s = str(g, key);
        if (s != null && !SOUND_KEYS.contains(s)) r.error(where, "gameplay." + key + " '" + s + "' is not a known sound");
    }

    private static void range(JsonObject g, String key, double lo, double hi, String where, ValidationReport r) {
        JsonElement e = g.get(key);
        if (e == null) return;
        if (!e.isJsonPrimitive() || !e.getAsJsonPrimitive().isNumber()) { r.error(where, "gameplay." + key + " must be a number"); return; }
        double v = e.getAsDouble();
        if (v < lo || v > hi) r.error(where, "gameplay." + key + " = " + v + " is outside " + lo + "-" + hi);
    }

    private static String str(JsonObject g, String k) {
        JsonElement e = g.get(k);
        return e != null && e.isJsonPrimitive() ? e.getAsString() : null;
    }

    private static boolean bool(JsonObject g, String k) {
        JsonElement e = g.get(k);
        return e != null && e.isJsonPrimitive() && e.getAsBoolean();
    }
}
