package dev.zeorez.historicalnationsarsenal.client.item;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.resources.ResourceLocation;

import java.io.Reader;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Minimal player for Blockbench Bedrock animations (.animation.json): linear and step keyframes of bone
 * rotation and position, applied on top of the bones' rest pose. Animation names are matched by suffix,
 * so "animation.kar98k.reload" is found as "reload".
 */
public final class BedrockAnimations {
    private BedrockAnimations() {}

    record Key(float time, float[] value) {}
    record Channel(List<Key> keys) {
        float[] sample(float t) {
            if (keys.isEmpty()) return new float[3];
            if (t <= keys.get(0).time) return keys.get(0).value;
            for (int i = 1; i < keys.size(); i++) {
                Key b = keys.get(i);
                if (t <= b.time) {
                    Key a = keys.get(i - 1);
                    float f = (t - a.time) / Math.max(1e-4f, b.time - a.time);
                    return new float[]{a.value[0] + (b.value[0] - a.value[0]) * f, a.value[1] + (b.value[1] - a.value[1]) * f, a.value[2] + (b.value[2] - a.value[2]) * f};
                }
            }
            return keys.get(keys.size() - 1).value;
        }
    }
    public record Animation(float length, boolean loop, Map<String, Channel> rotation, Map<String, Channel> position) {
        /** Adds this animation at time t (seconds) to the model's bones. */
        public void apply(GeoItemModels.Model model, float time) {
            final float t = loop && length > 0 ? time % length : time;
            rotation.forEach((bone, ch) -> {
                ModelPart p = model.bones.get(bone);
                if (p == null) return;
                float[] r = ch.sample(t);
                p.xRot += (float) Math.toRadians(r[0]); p.yRot += (float) Math.toRadians(r[1]); p.zRot += (float) Math.toRadians(r[2]);
            });
            position.forEach((bone, ch) -> {
                ModelPart p = model.bones.get(bone);
                if (p == null) return;
                float[] v = ch.sample(t);
                p.x += v[0]; p.y -= v[1]; p.z += v[2];
            });
        }
    }

    private static final Map<String, Optional<Map<String, Animation>>> CACHE = new ConcurrentHashMap<>();

    public static void clear() { CACHE.clear(); }

    public static Animation get(String path, String name) {
        if (path == null || path.isEmpty()) return null;
        Map<String, Animation> all = CACHE.computeIfAbsent(path, BedrockAnimations::load).orElse(Map.of());
        for (var e : all.entrySet()) if (e.getKey().equals(name) || e.getKey().endsWith("." + name)) return e.getValue();
        return null;
    }

    private static Optional<Map<String, Animation>> load(String path) {
        ResourceLocation rl = new ResourceLocation(HistoricalNationsArsenal.MODID, path);
        try (Reader r = Minecraft.getInstance().getResourceManager().openAsReader(rl)) {
            JsonObject anims = JsonParser.parseReader(r).getAsJsonObject().getAsJsonObject("animations");
            Map<String, Animation> out = new LinkedHashMap<>();
            for (var e : anims.entrySet()) out.put(e.getKey(), parse(e.getValue().getAsJsonObject()));
            return Optional.of(out);
        } catch (Exception e) {
            HistoricalNationsArsenal.LOGGER.error("[HNA] cannot read animations {}: {}", rl, e.toString());
            return Optional.empty();
        }
    }

    private static Animation parse(JsonObject a) {
        float len = a.has("animation_length") ? a.get("animation_length").getAsFloat() : 0;
        boolean loop = a.has("loop") && a.get("loop").isJsonPrimitive() && a.get("loop").getAsJsonPrimitive().isBoolean() && a.get("loop").getAsBoolean();
        Map<String, Channel> rot = new HashMap<>(), pos = new HashMap<>();
        if (a.has("bones")) for (var b : a.getAsJsonObject("bones").entrySet()) {
            JsonObject bo = b.getValue().getAsJsonObject();
            if (bo.has("rotation")) rot.put(b.getKey(), channel(bo.get("rotation")));
            if (bo.has("position")) pos.put(b.getKey(), channel(bo.get("position")));
        }
        return new Animation(len, loop, rot, pos);
    }

    private static Channel channel(JsonElement e) {
        List<Key> keys = new ArrayList<>();
        if (e.isJsonArray()) keys.add(new Key(0, vec(e.getAsJsonArray())));
        else for (var k : e.getAsJsonObject().entrySet()) {
            JsonElement v = k.getValue();
            float[] val;
            if (v.isJsonArray()) val = vec(v.getAsJsonArray());
            else {
                JsonObject o = v.getAsJsonObject();
                val = vec((o.has("post") ? o.get("post") : o.get("vector")).getAsJsonArray());
            }
            keys.add(new Key(Float.parseFloat(k.getKey()), val));
        }
        keys.sort(Comparator.comparingDouble(Key::time));
        return new Channel(keys);
    }

    private static float[] vec(JsonArray a) {
        float[] v = new float[3];
        for (int i = 0; i < 3 && i < a.size(); i++) v[i] = a.get(i).isJsonPrimitive() && a.get(i).getAsJsonPrimitive().isNumber() ? a.get(i).getAsFloat() : 0;
        return v;
    }
}
