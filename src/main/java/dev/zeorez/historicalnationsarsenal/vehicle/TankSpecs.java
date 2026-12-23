package dev.zeorez.historicalnationsarsenal.vehicle;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Per-tank gun, turret, crew and armour data from hna/armour/tanks.json. The same file drives the MTS pack generator,
 * so model pivots, seats and the combat code cannot drift apart. All combat values are fictional gameplay points.
 */
public final class TankSpecs {
    public record Seat(double x, double z) {
        public boolean at(double px, double pz) { return Math.abs(px - x) < .01 && Math.abs(pz - z) < .01; }
    }
    public record Spec(String id, int health,
                       double turretX, double turretY, double turretZ, float traverse, float limit,
                       double gunY, double gunZ, double muzzle, float elevationUp, float elevationDown,
                       double reloadScale, double penetration, double damage, boolean shellRound, double speedScale, double kick,
                       Double coaxX, double coaxLength,
                       Seat gunner, Seat loader, Seat commander,
                       double front, double frontSlope, double side, double sideSlope, double rear, double roof,
                       double trackRadius, double trackStep, double trackHalf,
                       double opticForward, double opticUp) {}

    /** What a round does to a tank's armour. */
    public enum Outcome { PENETRATION, NO_PENETRATION, RICOCHET }
    public record Hit(Outcome outcome, String zone, double damage) {}

    private static final Map<String, Spec> BY_ID;
    static {
        var map = new LinkedHashMap<String, Spec>();
        for (String file : new String[]{"tanks.json", "soviet.json"}) try (var in = TankSpecs.class.getResourceAsStream("/hna/armour/" + file)) {
            if (in == null) throw new IllegalStateException(file + " missing");
            JsonArray tanks = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("tanks");
            for (var e : tanks) {
                Spec s = parse(e.getAsJsonObject());
                if (map.putIfAbsent(s.id(), s) != null) throw new IllegalStateException("Duplicate tank " + s.id());
            }
        } catch (java.io.IOException ex) {
            throw new IllegalStateException(ex);
        }
        BY_ID = Collections.unmodifiableMap(map);
    }

    private TankSpecs() {}

    public static Map<String, Spec> all() { return BY_ID; }
    public static Spec get(String id) { return BY_ID.get(id); }

    private static Seat seat(JsonObject seats, String key) {
        if (!seats.has(key) || seats.get(key).isJsonNull()) return null;
        var a = seats.getAsJsonArray(key);
        return new Seat(a.get(0).getAsDouble(), a.get(1).getAsDouble());
    }

    private static Spec parse(JsonObject o) {
        var t = o.getAsJsonObject("turret");
        var g = o.getAsJsonObject("gun");
        var el = g.getAsJsonArray("elevation");
        var c = o.has("coax") && !o.get("coax").isJsonNull() ? o.getAsJsonObject("coax") : null;
        var seats = o.getAsJsonObject("seats");
        var a = o.getAsJsonObject("armour");
        var tr = o.getAsJsonObject("tracks");
        var op = o.getAsJsonObject("optic");
        return new Spec(o.get("id").getAsString(), o.get("health").getAsInt(),
                t.has("x") ? t.get("x").getAsDouble() : 0, t.get("y").getAsDouble(), t.get("z").getAsDouble(), t.get("traverse").getAsFloat(), t.get("limit").getAsFloat(),
                g.get("y").getAsDouble(), g.get("z").getAsDouble(), g.get("muzzle").getAsDouble(),
                el.get(0).getAsFloat(), el.get(1).getAsFloat(),
                g.get("reloadScale").getAsDouble(), g.get("penetration").getAsDouble(), g.get("damage").getAsDouble(),
                "shell".equals(g.get("round").getAsString()), g.get("speedScale").getAsDouble(), g.get("kick").getAsDouble(),
                c == null ? null : c.get("x").getAsDouble(), c == null ? 0 : c.get("length").getAsDouble(),
                seat(seats, "gunner"), seat(seats, "loader"), seat(seats, "commander"),
                a.get("front").getAsDouble(), a.get("frontSlope").getAsDouble(), a.get("side").getAsDouble(),
                a.get("sideSlope").getAsDouble(), a.get("rear").getAsDouble(), a.get("roof").getAsDouble(),
                tr.get("radius").getAsDouble(), tr.get("step").getAsDouble(), tr.get("half").getAsDouble(),
                op.get("forward").getAsDouble(), op.get("up").getAsDouble());
    }

    /** Ricochet when the round meets the plate further than this from its normal. */
    public static final double RICOCHET_DEGREES = 70;
    /** Damage left over from a hit that does not penetrate: shock and spalling. */
    public static final double SHOCK = .12;

    /**
     * Resolves a hit on target armour. {@code lx, ly, lz} is the round's travel direction in the target's own frame
     * (+z forward, +x left, y up), normalised. {@code range} is the distance flown in blocks.
     */
    public static Hit resolve(Spec target, double lx, double ly, double lz, double penetration, double damage, double range) {
        String zone;
        double armour, nx, ny, nz;
        if (ly < -.6) { zone = "roof"; armour = target.roof(); nx = 0; ny = 1; nz = 0; }
        else if (Math.abs(lz) >= Math.abs(lx)) {
            if (lz < 0) {   // travelling backwards along the hull: strikes the front
                zone = "front"; armour = target.front();
                double s = Math.toRadians(target.frontSlope());
                nx = 0; ny = Math.sin(s); nz = Math.cos(s);
            } else { zone = "rear"; armour = target.rear(); nx = 0; ny = 0; nz = -1; }
        } else {
            zone = "side"; armour = target.side();
            double s = Math.toRadians(target.sideSlope());
            nx = lx < 0 ? Math.cos(s) : -Math.cos(s); ny = Math.sin(s); nz = 0;
        }
        double cos = -(lx * nx + ly * ny + lz * nz);
        if (cos < Math.cos(Math.toRadians(RICOCHET_DEGREES))) return new Hit(Outcome.RICOCHET, zone, 0);
        double effective = armour / Math.max(cos, .25);
        double reach = penetration * Math.max(.7, 1 - range / 1500);
        if (reach >= effective) return new Hit(Outcome.PENETRATION, zone, damage * ("rear".equals(zone) ? 1.25 : 1));
        return new Hit(Outcome.NO_PENETRATION, zone, damage * SHOCK);
    }
}
