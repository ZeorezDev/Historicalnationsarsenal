package dev.zeorez.historicalnationsarsenal.content;

/**
 * Asset references for a content item. Paths are relative to the mod's asset namespace.
 *
 * @param model             runtime model (item/armor/geo model path)
 * @param texture           runtime texture path
 * @param animation         animation file, or empty when the item has none
 * @param blockbenchSource  editable .bbmodel kept in art/blockbench (required for original 3D models)
 */
public record ModelReference(String model, String texture, String animation, String blockbenchSource) {
    public ModelReference {
        model = nz(model); texture = nz(texture); animation = nz(animation); blockbenchSource = nz(blockbenchSource);
    }
    private static String nz(String s) { return s == null ? "" : s.trim(); }
    public boolean hasAnimation() { return !animation.isEmpty(); }
}
