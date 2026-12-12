package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Abstract, fictional Minecraft gameplay values (protection points, durability, cooldown ticks...).
 * Never real-world specifications. Server operators may override them without adding content IDs.
 */
public final class GameplayValues {
    public static final GameplayValues EMPTY = new GameplayValues(Map.of());
    private final Map<String, JsonElement> values;

    private GameplayValues(Map<String, JsonElement> values) { this.values = values; }

    public static GameplayValues of(JsonObject json) {
        if (json == null) return EMPTY;
        Map<String, JsonElement> m = new LinkedHashMap<>();
        for (var e : json.entrySet()) m.put(e.getKey(), e.getValue().deepCopy());
        return new GameplayValues(Collections.unmodifiableMap(m));
    }

    /** Returns a copy where every key of {@code overrides} replaces this value set's key. */
    public GameplayValues overlay(JsonObject overrides) {
        if (overrides == null || overrides.size() == 0) return this;
        Map<String, JsonElement> m = new LinkedHashMap<>(values);
        for (var e : overrides.entrySet()) m.put(e.getKey(), e.getValue().deepCopy());
        return new GameplayValues(Collections.unmodifiableMap(m));
    }

    public boolean has(String key) { return values.containsKey(key); }
    public Map<String, JsonElement> asMap() { return values; }

    public double getDouble(String key, double fallback) {
        JsonElement e = values.get(key);
        try { return e != null && e.isJsonPrimitive() ? e.getAsDouble() : fallback; } catch (RuntimeException ex) { return fallback; }
    }
    public int getInt(String key, int fallback) {
        JsonElement e = values.get(key);
        try { return e != null && e.isJsonPrimitive() ? e.getAsInt() : fallback; } catch (RuntimeException ex) { return fallback; }
    }
    public String getString(String key, String fallback) {
        JsonElement e = values.get(key);
        return e != null && e.isJsonPrimitive() ? e.getAsString() : fallback;
    }
    public boolean getBoolean(String key, boolean fallback) {
        JsonElement e = values.get(key);
        return e != null && e.isJsonPrimitive() ? e.getAsBoolean() : fallback;
    }
}
