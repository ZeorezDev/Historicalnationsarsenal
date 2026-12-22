package dev.zeorez.historicalnationsarsenal.naval;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * One vessel class of the HNA naval engine, read from {@code hna/naval/hulls.json}. All values are fictional gameplay
 * numbers in blocks and ticks. Local frame: +Z is the bow, +X is port (the helmsman's left), y = 0 is the waterline.
 */
public record HullSpec(String id, String category, int year, int retired,
                       double length, double beam, double draft, double height,
                       double mass, double maxSpeed, double reverseSpeed, double accel, double turnRate,
                       double fuelCapacity, double burn, String fuelKind, double health, int cargoRows,
                       double wake, boolean submarine, double maxDepth, double oxygen,
                       List<Box> solids, List<Station> stations, List<Pivot> pivots, List<Box> rooms, List<Gun> guns,
                       boolean fishing, Rig rig, int icebreaker) {

    /** Where the shared trawl gear sits on this hull: model offset (blocks) and scale. */
    public record Rig(double y, double z, double scale) {}

    /** Engine sound family: steam reciprocating, diesel, petrol launch or turbine. */
    public String engine() {
        if (fuelKind.equals("coal")) return "engine_steam";
        if (submarine) return "engine_diesel";
        if (length < 13) return "engine_small";
        return category.equals("civilian") || length < 28 ? "engine_diesel" : "engine_large";
    }

    /** A solid local box: floors, walls, bulkheads and the hull itself. Players collide with these. */
    public record Box(double x0, double y0, double z0, double x1, double y1, double z1) {
        public boolean containsXZ(double x, double z, double margin) {
            return x >= x0 - margin && x <= x1 + margin && z >= z0 - margin && z <= z1 + margin;
        }
        public boolean contains(double x, double y, double z) {
            return x >= x0 && x <= x1 && y >= y0 && y <= y1 && z >= z0 && z <= z1;
        }
    }

    /**
     * helm, cargo, fuel, anchor, repair, ladder (target = where the climber ends up), info, seat*, gun (ref = gun index:
     * the gunner rides at the target point and lays that mount).
     */
    public record Station(String kind, double x, double y, double z, double tx, double ty, double tz, int ref) {}

    /**
     * A gun mount. kind picks the fictional gameplay class (see {@link NavalGunnery.Kind}); the turret group
     * {@code turret_<i>} turns about (x, y, z), barrels {@code barrel_<i>} elevate about the trunnion {@code axis} above
     * it and recoil along their length. Arcs [arcMin, arcMax] are degrees counter-clockwise from starboard (-) through
     * bow (0) to port (+); e.g. [-145, 145] for a bow mount or [35, 325] for a stern mount centred on 180.
     */
    public record Gun(String kind, double x, double y, double z, int barrels, double spacing, double length, double axis,
                      double arcMin, double arcMax, double elevMin, double elevMax, double blind) {
        /** Inside the sector masked by the ship's own superstructure (blind degrees either side of the stowed bearing)? */
        public boolean masked(double bearing) {
            return blind > 0 && Math.abs(net.minecraft.util.Mth.wrapDegrees(bearing - stow())) < blind;
        }
        public double arcMid() { return (arcMin + arcMax) * 0.5; }
        public double arcHalf() { return Math.abs(arcMax - arcMin) * 0.5; }
        public float stow() { return arcHalf() >= 180 ? 0f : net.minecraft.util.Mth.wrapDegrees((float) arcMid()); }
        public boolean inArc(double bearing) {
            return arcHalf() >= 180 || Math.abs(net.minecraft.util.Mth.wrapDegrees(bearing - arcMid())) <= arcHalf() + 1e-4;
        }
    }

    /** A moving model group (prop*, rudder*, anchor*) and the point it turns about. */
    public record Pivot(String group, double x, double y, double z) {}

    /** Reserve the full stowed beam of side batteries at launch. */
    public double launchBeam() {
        double w = beam;
        for (Gun g : guns) w = Math.max(w,2*(Math.abs(g.x())+Math.abs(Math.sin(Math.toRadians(g.stow())))*g.length()));
        return w;
    }
    public double halfDiagonal() { return Math.sqrt(length * length + beam * beam) / 2; }

    private static final Map<String, HullSpec> BY_ID;
    static {
        var map = new LinkedHashMap<String, HullSpec>();
        try (var in = HullSpec.class.getResourceAsStream("/hna/naval/hulls.json")) {
            if (in == null) throw new IllegalStateException("hna/naval/hulls.json missing");
            JsonArray hulls = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("hulls");
            for (JsonElement e : hulls) {
                HullSpec s = parse(e.getAsJsonObject());
                map.put(s.id(), s);
            }
        } catch (java.io.IOException ex) {
            throw new IllegalStateException("cannot read hna/naval/hulls.json", ex);
        }
        BY_ID = Collections.unmodifiableMap(map);
    }

    public static Map<String, HullSpec> all() { return BY_ID; }
    public static HullSpec get(String id) { return BY_ID.get(id); }

    private static double d(JsonObject o, String k, double def) { return o.has(k) ? o.get(k).getAsDouble() : def; }

    private static List<Box> boxes(JsonObject o, String key) {
        var out = new ArrayList<Box>();
        if (o.has(key)) for (JsonElement b : o.getAsJsonArray(key)) {
            JsonArray a = b.getAsJsonArray();
            double x0 = a.get(0).getAsDouble(), y0 = a.get(1).getAsDouble(), z0 = a.get(2).getAsDouble();
            double x1 = a.get(3).getAsDouble(), y1 = a.get(4).getAsDouble(), z1 = a.get(5).getAsDouble();
            out.add(new Box(Math.min(x0, x1), Math.min(y0, y1), Math.min(z0, z1), Math.max(x0, x1), Math.max(y0, y1), Math.max(z0, z1)));
        }
        return List.copyOf(out);
    }

    static HullSpec parse(JsonObject o) {
        var stations = new ArrayList<Station>();
        if (o.has("stations")) for (JsonElement e : o.getAsJsonArray("stations")) {
            JsonObject s = e.getAsJsonObject();
            JsonArray p = s.getAsJsonArray("at");
            JsonArray t = s.has("to") ? s.getAsJsonArray("to") : p;
            stations.add(new Station(s.get("kind").getAsString(), p.get(0).getAsDouble(), p.get(1).getAsDouble(), p.get(2).getAsDouble(),
                    t.get(0).getAsDouble(), t.get(1).getAsDouble(), t.get(2).getAsDouble(), s.has("ref") ? s.get("ref").getAsInt() : -1));
        }
        var guns = new ArrayList<Gun>();
        if (o.has("guns")) for (JsonElement e : o.getAsJsonArray("guns")) {
            JsonObject g = e.getAsJsonObject();
            JsonArray at = g.getAsJsonArray("at");
            JsonArray arc = g.has("arc") ? g.getAsJsonArray("arc") : null, elev = g.has("elev") ? g.getAsJsonArray("elev") : null;
            guns.add(new Gun(g.get("kind").getAsString(), at.get(0).getAsDouble(), at.get(1).getAsDouble(), at.get(2).getAsDouble(),
                    g.has("barrels") ? g.get("barrels").getAsInt() : 1, d(g, "spacing", .4), d(g, "length", 2), d(g, "axis", .5),
                    arc == null ? -150 : arc.get(0).getAsDouble(), arc == null ? 150 : arc.get(1).getAsDouble(),
                    elev == null ? -5 : elev.get(0).getAsDouble(), elev == null ? 30 : elev.get(1).getAsDouble(), d(g, "blind", 0)));
        }
        var pivots = new ArrayList<Pivot>();
        if (o.has("pivots")) for (var e : o.getAsJsonObject("pivots").entrySet()) {
            JsonArray p = e.getValue().getAsJsonArray();
            pivots.add(new Pivot(e.getKey(), p.get(0).getAsDouble(), p.get(1).getAsDouble(), p.get(2).getAsDouble()));
        }
        JsonArray r = o.has("rig") ? o.getAsJsonArray("rig") : null;
        return new HullSpec(o.get("id").getAsString(), o.get("category").getAsString(),
                o.get("year").getAsInt(), o.has("retired") ? o.get("retired").getAsInt() : 9999,
                d(o, "length", 10), d(o, "beam", 3), d(o, "draft", 1), d(o, "height", 4),
                d(o, "mass", 100), d(o, "maxSpeed", .2), d(o, "reverseSpeed", .08), d(o, "accel", .003), d(o, "turnRate", 1.2),
                d(o, "fuel", 10000), d(o, "burn", 1), o.has("fuelKind") ? o.get("fuelKind").getAsString() : "coal",
                d(o, "health", 100), o.has("cargoRows") ? o.get("cargoRows").getAsInt() : 0,
                d(o, "wake", 1), o.has("submarine") && o.get("submarine").getAsBoolean(), d(o, "maxDepth", 0), d(o, "oxygen", 0),
                boxes(o, "solids"), List.copyOf(stations), List.copyOf(pivots), boxes(o, "rooms"), List.copyOf(guns),
                o.has("fishing") && o.get("fishing").getAsBoolean(),
                r == null ? new Rig(0, 0, 1) : new Rig(r.get(0).getAsDouble(), r.get(1).getAsDouble(), r.get(2).getAsDouble()),
                o.has("icebreaker") ? o.get("icebreaker").getAsInt() : 0);
    }
}
