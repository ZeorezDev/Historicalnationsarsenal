package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.server.MinecraftServer;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * A nation's navy for HNC's {@code /n info}: the state-registered vessels (VehicleOwnership kind STATE, owned by the
 * nation), counted per ship type from the vehicle register. Vessels need not be loaded; sunk hulls leave the register.
 */
public final class NavalFleet {
    private NavalFleet() {}

    /** Ship types in display order. Lang keys: hn.panel.navy_<lowercase name>. */
    public enum ShipType {
        BATTLESHIP, BATTLECRUISER, HEAVY_CRUISER, LIGHT_CRUISER, DESTROYER, TORPEDO_BOAT, FAST_ATTACK, MINESWEEPER, PATROL,
        SUBMARINE, LINER, CARGO, TANKER, TRANSPORT, FERRY, TUG, FISHING, RIVER, RESCUE, ICEBREAKER, OTHER
    }

    private static final Map<String, ShipType> TYPES = Map.ofEntries(
            Map.entry("de_bismarck", ShipType.BATTLESHIP), Map.entry("de_tirpitz", ShipType.BATTLESHIP),
            Map.entry("de_scharnhorst", ShipType.BATTLECRUISER), Map.entry("de_gneisenau", ShipType.BATTLECRUISER),
            Map.entry("de_admiral_hipper", ShipType.HEAVY_CRUISER), Map.entry("de_prinz_eugen", ShipType.HEAVY_CRUISER),
            Map.entry("de_admiral_graf_spee", ShipType.HEAVY_CRUISER), Map.entry("de_deutschland", ShipType.HEAVY_CRUISER),
            Map.entry("de_nuernberg", ShipType.LIGHT_CRUISER), Map.entry("de_leipzig", ShipType.LIGHT_CRUISER),
            Map.entry("de_z1_1934", ShipType.DESTROYER), Map.entry("de_z17_1936", ShipType.DESTROYER), Map.entry("de_z23_1936a", ShipType.DESTROYER),
            Map.entry("de_t22_1939", ShipType.TORPEDO_BOAT), Map.entry("de_s100", ShipType.FAST_ATTACK),
            Map.entry("de_m1935", ShipType.MINESWEEPER), Map.entry("de_vorpostenboot", ShipType.PATROL),
            Map.entry("de_bremen", ShipType.LINER), Map.entry("de_europa", ShipType.LINER),
            Map.entry("de_cargo_steamer", ShipType.CARGO), Map.entry("de_hansa_a", ShipType.CARGO), Map.entry("de_coaster", ShipType.CARGO),
            Map.entry("de_tanker", ShipType.TANKER), Map.entry("de_transport", ShipType.TRANSPORT), Map.entry("de_ferry", ShipType.FERRY),
            Map.entry("de_harbour_tug", ShipType.TUG), Map.entry("de_trawler", ShipType.FISHING));

    private static final Map<String, ShipType> SOVIET = new java.util.HashMap<>();
    private static void soviet(ShipType t, String... ids) { for (String id : ids) SOVIET.put("su_" + id, t); }
    static {
        soviet(ShipType.BATTLESHIP, "marat", "oktyabrskaya_revolyutsiya", "parizhskaya_kommuna", "arkhangelsk", "sovetsky_soyuz");
        soviet(ShipType.BATTLECRUISER, "kronshtadt");
        soviet(ShipType.LIGHT_CRUISER, "kirov", "voroshilov", "maxim_gorky", "molotov", "kalinin", "kaganovich", "krasny_kavkaz", "krasny_krym", "chervona_ukraina", "admiral_makarov");
        soviet(ShipType.DESTROYER, "novik", "leningrad", "minsk", "tashkent", "gnevny", "storozhevoy", "ognevoy", "skoryy");
        soviet(ShipType.FAST_ATTACK, "g5", "d3");
        soviet(ShipType.PATROL, "uragan", "mo4", "pr122");
        soviet(ShipType.MINESWEEPER, "fugas", "marti");
        soviet(ShipType.RIVER, "bka1124", "bka1125", "zheleznyakov");
        soviet(ShipType.RESCUE, "kommuna", "epron_rescue");
        soviet(ShipType.FISHING, "motobot", "seiner", "trawler_rt");
        soviet(ShipType.TUG, "harbour_tug");
        soviet(ShipType.FERRY, "moskvitch", "moscow_canal");
        soviet(ShipType.CARGO, "river_barge", "lesovoz", "liberty");
        soviet(ShipType.TANKER, "sovetskaya_neft");
        soviet(ShipType.LINER, "kooperatsiya", "krim", "abkhaziya", "iosif_stalin");
        soviet(ShipType.ICEBREAKER, "ib_stalin", "ib_kaganovich", "ib_mikoyan", "ib_lenin");
    }

    public static ShipType type(String hullId) {
        ShipType t = TYPES.getOrDefault(hullId, SOVIET.get(hullId));
        if (t != null) return t;
        HullSpec s = HullSpec.get(hullId);
        return s != null && "submarine".equals(s.category()) ? ShipType.SUBMARINE : ShipType.OTHER;
    }

    /** Vessels the nation owns as state property, per type (only types with at least one vessel). */
    public static Map<ShipType, Integer> count(MinecraftServer server, UUID nation) {
        Map<ShipType, Integer> out = new EnumMap<>(ShipType.class);
        for (VehicleOwnership.Entry e : VehicleOwnership.get(server).view().values()) {
            if (e.kind() != VehicleOwnership.Kind.STATE || !nation.equals(e.owner()) || e.vehicle() == null || !e.vehicle().startsWith("naval:")) continue;
            out.merge(type(e.vehicle().substring(6)), 1, Integer::sum);
        }
        return out;
    }

    /** HNC nation-info rows: the total, then one row per ship type present. */
    static List<String[]> rows(MinecraftServer server, UUID nation) {
        Map<ShipType, Integer> c = count(server, nation);
        List<String[]> rows = new ArrayList<>();
        int total = c.values().stream().mapToInt(Integer::intValue).sum();
        rows.add(new String[]{"navy", total == 0 ? "@none" : Integer.toString(total)});
        c.forEach((t, n) -> rows.add(new String[]{"navy_" + t.name().toLowerCase(java.util.Locale.ROOT), Integer.toString(n)}));
        return rows;
    }

    public static void install() { HncBridge.registerNationInfo(NavalFleet::rows); }
}
