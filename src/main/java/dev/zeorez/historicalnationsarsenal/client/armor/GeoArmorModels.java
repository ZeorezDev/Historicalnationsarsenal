package dev.zeorez.historicalnationsarsenal.client.armor;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;

import java.io.Reader;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Builds humanoid armor models from Blockbench "Bedrock Entity" geometry (.geo.json, box UV).
 *
 * Top-level bones must be named after the vanilla humanoid parts (head, body, right_arm, left_arm,
 * right_leg, left_leg); their geometry is attached to that part, so it follows every pose that the
 * wearer's renderer applies (players, Recruits, other humanoid renderers). Child bones and rotated
 * cubes become child parts. Bedrock model space maps to Java model space as x' = x, y' = 24 - y,
 * z' = z, rotations unchanged (verified against the vanilla humanoid geometry in both editions).
 */
public final class GeoArmorModels {
    private GeoArmorModels() {}

    private static final Map<String, Optional<HumanoidModel<LivingEntity>>> CACHE = new ConcurrentHashMap<>();
    private static final Map<String, float[]> VANILLA_PIVOTS = Map.of(
            "head", new float[]{0, 0, 0}, "body", new float[]{0, 0, 0},
            "right_arm", new float[]{-5, 2, 0}, "left_arm", new float[]{5, 2, 0},
            "right_leg", new float[]{-1.9f, 12, 0}, "left_leg", new float[]{1.9f, 12, 0});

    public static void clear() { CACHE.clear(); }

    public static HumanoidModel<LivingEntity> get(String path) { return get(path, 0); }

    /**
     * @param headLift units the wearer's head box is raised above the vanilla humanoid head (Recruits'
     *                 villager-look soldiers raise it by 2 because a villager head is 10 tall, not 8)
     */
    public static HumanoidModel<LivingEntity> get(String path, int headLift) {
        return CACHE.computeIfAbsent(path + "#" + headLift, k -> load(path, headLift)).orElse(null);
    }

    private static Optional<HumanoidModel<LivingEntity>> load(String path, int headLift) {
        ResourceLocation rl = new ResourceLocation(HistoricalNationsArsenal.MODID, path);
        try (Reader r = Minecraft.getInstance().getResourceManager().openAsReader(rl)) {
            JsonObject geo = JsonParser.parseReader(r).getAsJsonObject()
                    .getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject();
            return Optional.of(new HumanoidModel<>(build(geo, rl.toString(), headLift).bakeRoot()));
        } catch (Exception e) {
            HistoricalNationsArsenal.LOGGER.error("[HNA] cannot build armor model {}: {}", rl, e.toString());
            return Optional.empty();
        }
    }

    /** Converts one geometry; package-visible for tests. */
    static LayerDefinition build(JsonObject geo, String name, int headLift) {
        JsonObject desc = geo.getAsJsonObject("description");
        int tw = desc.get("texture_width").getAsInt();
        int th = desc.get("texture_height").getAsInt();

        Map<String, JsonObject> bones = new LinkedHashMap<>();
        Map<String, List<String>> children = new HashMap<>();
        for (JsonElement e : geo.getAsJsonArray("bones")) {
            JsonObject b = e.getAsJsonObject();
            String bn = b.get("name").getAsString();
            bones.put(bn, b);
            if (b.has("parent")) children.computeIfAbsent(b.get("parent").getAsString(), k -> new ArrayList<>()).add(bn);
        }

        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        for (String part : List.of("head", "body", "right_arm", "left_arm", "right_leg", "left_leg")) {
            float[] pv = VANILLA_PIVOTS.get(part);
            // Raising the reference pivot moves every cube of the part up by headLift (Java y points down).
            Node node = new Node(part.equals("head") ? new float[]{pv[0], pv[1] + headLift, pv[2]} : pv);
            JsonObject bone = bones.get(part);
            if (bone != null) collect(node, bone, bones, children, name);
            PartDefinition pd = root.addOrReplaceChild(part, node.cubes, PartPose.offset(pv[0], pv[1], pv[2]));
            node.emitChildren(pd);
        }
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        for (String bn : bones.keySet()) {
            JsonObject b = bones.get(bn);
            if (!b.has("parent") && !VANILLA_PIVOTS.containsKey(bn))
                HistoricalNationsArsenal.LOGGER.warn("[HNA] {}: top-level bone '{}' is not a humanoid part and is ignored", name, bn);
        }
        return LayerDefinition.create(mesh, tw, th);
    }

    /** A Java part under construction: its own cubes plus posed children. */
    private static final class Node {
        final float[] pivot;
        final CubeListBuilder cubes = CubeListBuilder.create();
        final List<Object[]> kids = new ArrayList<>(); // {name, Node, PartPose}
        Node(float[] pivot) { this.pivot = pivot; }

        void emitChildren(PartDefinition pd) {
            for (Object[] k : kids) {
                Node n = (Node) k[1];
                PartDefinition c = pd.addOrReplaceChild((String) k[0], n.cubes, (PartPose) k[2]);
                n.emitChildren(c);
            }
        }
    }

    private static int uid = 0;

    private static void collect(Node node, JsonObject bone, Map<String, JsonObject> bones, Map<String, List<String>> children, String name) {
        boolean boneMirror = bone.has("mirror") && bone.get("mirror").getAsBoolean();
        if (bone.has("cubes")) {
            for (JsonElement ce : bone.getAsJsonArray("cubes")) {
                JsonObject c = ce.getAsJsonObject();
                float[] o = vec(c.getAsJsonArray("origin"));
                float[] s = vec(c.getAsJsonArray("size"));
                float inflate = c.has("inflate") ? c.get("inflate").getAsFloat() : 0;
                boolean mirror = c.has("mirror") ? c.get("mirror").getAsBoolean() : boneMirror;
                if (!c.has("uv") || !c.get("uv").isJsonArray()) {
                    HistoricalNationsArsenal.LOGGER.warn("[HNA] {}: cube in bone '{}' has per-face UV; box UV required, cube skipped",
                            name, bone.get("name").getAsString());
                    continue;
                }
                JsonArray uv = c.getAsJsonArray("uv");
                int u = Math.round(uv.get(0).getAsFloat()), v = Math.round(uv.get(1).getAsFloat());
                float[] min = {o[0], 24 - o[1] - s[1], o[2]};
                float[] rot = c.has("rotation") ? vec(c.getAsJsonArray("rotation")) : null;
                if (rot != null && (rot[0] != 0 || rot[1] != 0 || rot[2] != 0)) {
                    float[] cp = toJava(vec(c.getAsJsonArray("pivot")));
                    Node child = new Node(cp);
                    child.cubes.texOffs(u, v).mirror(mirror)
                            .addBox(min[0] - cp[0], min[1] - cp[1], min[2] - cp[2], s[0], s[1], s[2], new CubeDeformation(inflate));
                    node.kids.add(new Object[]{"c" + (uid++), child, pose(cp, node.pivot, rot)});
                } else {
                    node.cubes.texOffs(u, v).mirror(mirror)
                            .addBox(min[0] - node.pivot[0], min[1] - node.pivot[1], min[2] - node.pivot[2], s[0], s[1], s[2], new CubeDeformation(inflate));
                }
            }
        }
        for (String kid : children.getOrDefault(bone.get("name").getAsString(), List.of())) {
            JsonObject kb = bones.get(kid);
            float[] kp = toJava(kb.has("pivot") ? vec(kb.getAsJsonArray("pivot")) : new float[]{0, 0, 0});
            float[] kr = kb.has("rotation") ? vec(kb.getAsJsonArray("rotation")) : new float[]{0, 0, 0};
            Node child = new Node(kp);
            collect(child, kb, bones, children, name);
            node.kids.add(new Object[]{"b_" + kid, child, pose(kp, node.pivot, kr)});
        }
    }

    private static PartPose pose(float[] pivot, float[] parentPivot, float[] rotDeg) {
        return PartPose.offsetAndRotation(pivot[0] - parentPivot[0], pivot[1] - parentPivot[1], pivot[2] - parentPivot[2],
                (float) Math.toRadians(rotDeg[0]), (float) Math.toRadians(rotDeg[1]), (float) Math.toRadians(rotDeg[2]));
    }

    private static float[] toJava(float[] p) { return new float[]{p[0], 24 - p[1], p[2]}; }

    private static float[] vec(JsonArray a) { return new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()}; }

}
