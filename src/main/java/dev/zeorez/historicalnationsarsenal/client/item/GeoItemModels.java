package dev.zeorez.historicalnationsarsenal.client.item;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.resources.ResourceLocation;

import java.io.Reader;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Builds held-item models from Blockbench "Bedrock Entity" geometry (.geo.json, box UV) with named bones,
 * so animations exported from Blockbench can move individual parts (bolt, magazine, trigger...).
 * Bedrock space maps to Java model space as x' = x, y' = 24 - y, z' = z (as for the armor models).
 */
public final class GeoItemModels {
    private GeoItemModels() {}

    /** A baked item model: its root part and every bone by name with its rest pose. */
    public static final class Model {
        public final ModelPart root;
        public final Map<String, ModelPart> bones;
        public final Map<String, PartPose> rest = new HashMap<>();
        Model(ModelPart root, Map<String, ModelPart> bones) {
            this.root = root; this.bones = bones;
            bones.forEach((k, p) -> rest.put(k, p.storePose()));
        }
        public void reset() { bones.forEach((k, p) -> p.loadPose(rest.get(k))); }
    }

    private static final Map<String, Optional<Model>> CACHE = new ConcurrentHashMap<>();

    public static void clear() { CACHE.clear(); }

    public static Model get(String path) { return CACHE.computeIfAbsent(path, GeoItemModels::load).orElse(null); }

    private static Optional<Model> load(String path) {
        ResourceLocation rl = new ResourceLocation(HistoricalNationsArsenal.MODID, path);
        try (Reader r = Minecraft.getInstance().getResourceManager().openAsReader(rl)) {
            JsonObject geo = JsonParser.parseReader(r).getAsJsonObject().getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject();
            return Optional.of(build(geo));
        } catch (Exception e) {
            HistoricalNationsArsenal.LOGGER.error("[HNA] cannot build item model {}: {}", rl, e.toString());
            return Optional.empty();
        }
    }

    private static Model build(JsonObject geo) {
        JsonObject desc = geo.getAsJsonObject("description");
        int tw = desc.get("texture_width").getAsInt(), th = desc.get("texture_height").getAsInt();
        Map<String, JsonObject> bones = new LinkedHashMap<>();
        Map<String, List<String>> children = new LinkedHashMap<>();
        List<String> tops = new ArrayList<>();
        for (JsonElement e : geo.getAsJsonArray("bones")) {
            JsonObject b = e.getAsJsonObject();
            String n = b.get("name").getAsString();
            bones.put(n, b);
            if (b.has("parent")) children.computeIfAbsent(b.get("parent").getAsString(), k -> new ArrayList<>()).add(n);
            else tops.add(n);
        }
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        Map<String, List<String>> paths = new LinkedHashMap<>();
        for (String t : tops) add(root, t, new float[]{0, 0, 0}, bones, children, paths, new ArrayList<>());
        ModelPart baked = LayerDefinition.create(mesh, tw, th).bakeRoot();
        Map<String, ModelPart> parts = new LinkedHashMap<>();
        paths.forEach((name, path) -> {
            ModelPart p = baked;
            for (String seg : path) p = p.getChild(seg);
            parts.put(name, p);
        });
        return new Model(baked, parts);
    }

    private static int uid;

    private static void add(PartDefinition parent, String name, float[] parentPivot, Map<String, JsonObject> bones,
                            Map<String, List<String>> children, Map<String, List<String>> paths, List<String> parentPath) {
        JsonObject b = bones.get(name);
        float[] pivot = toJava(b.has("pivot") ? vec(b.getAsJsonArray("pivot")) : new float[]{0, 0, 0});
        float[] rot = b.has("rotation") ? vec(b.getAsJsonArray("rotation")) : new float[]{0, 0, 0};
        CubeListBuilder cubes = CubeListBuilder.create();
        List<Object[]> rotated = new ArrayList<>();
        if (b.has("cubes")) for (JsonElement ce : b.getAsJsonArray("cubes")) {
            JsonObject c = ce.getAsJsonObject();
            if (!c.has("uv") || !c.get("uv").isJsonArray()) continue;
            float[] o = vec(c.getAsJsonArray("origin")), s = vec(c.getAsJsonArray("size"));
            float inflate = c.has("inflate") ? c.get("inflate").getAsFloat() : 0;
            boolean mirror = c.has("mirror") && c.get("mirror").getAsBoolean();
            JsonArray uv = c.getAsJsonArray("uv");
            int u = Math.round(uv.get(0).getAsFloat()), v = Math.round(uv.get(1).getAsFloat());
            float[] min = {o[0], 24 - o[1] - s[1], o[2]};
            float[] cr = c.has("rotation") ? vec(c.getAsJsonArray("rotation")) : null;
            if (cr != null && (cr[0] != 0 || cr[1] != 0 || cr[2] != 0)) {
                float[] cp = toJava(vec(c.getAsJsonArray("pivot")));
                CubeListBuilder cb = CubeListBuilder.create().texOffs(u, v).mirror(mirror)
                        .addBox(min[0] - cp[0], min[1] - cp[1], min[2] - cp[2], s[0], s[1], s[2], new CubeDeformation(inflate));
                rotated.add(new Object[]{cb, pose(cp, pivot, cr)});
            } else {
                cubes.texOffs(u, v).mirror(mirror)
                        .addBox(min[0] - pivot[0], min[1] - pivot[1], min[2] - pivot[2], s[0], s[1], s[2], new CubeDeformation(inflate));
            }
        }
        String seg = "b_" + name;
        PartDefinition pd = parent.addOrReplaceChild(seg, cubes, pose(pivot, parentPivot, rot));
        for (Object[] r : rotated) pd.addOrReplaceChild("c" + (uid++), (CubeListBuilder) r[0], (PartPose) r[1]);
        List<String> path = new ArrayList<>(parentPath);
        path.add(seg);
        paths.put(name, path);
        for (String k : children.getOrDefault(name, List.of())) add(pd, k, pivot, bones, children, paths, path);
    }

    private static PartPose pose(float[] p, float[] parent, float[] rotDeg) {
        return PartPose.offsetAndRotation(p[0] - parent[0], p[1] - parent[1], p[2] - parent[2],
                (float) Math.toRadians(rotDeg[0]), (float) Math.toRadians(rotDeg[1]), (float) Math.toRadians(rotDeg[2]));
    }

    private static float[] toJava(float[] p) { return new float[]{p[0], 24 - p[1], p[2]}; }
    private static float[] vec(JsonArray a) { return new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()}; }
}
