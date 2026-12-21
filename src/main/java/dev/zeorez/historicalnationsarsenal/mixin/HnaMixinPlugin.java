package dev.zeorez.historicalnationsarsenal.mixin;

import net.minecraftforge.fml.loading.LoadingModList;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Set;

/** Applies the MTS mixins only when Immersive Vehicles is installed, so the mod still loads without it. */
public final class HnaMixinPlugin implements IMixinConfigPlugin {
    private boolean mts;

    @Override public void onLoad(String mixinPackage) {
        mts = LoadingModList.get() != null && LoadingModList.get().getModFileById("mts") != null;
    }
    @Override public String getRefMapperConfig() { return null; }
    @Override public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        return !mixinClassName.contains(".mts.") || mts;
    }
    @Override public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {}
    @Override public List<String> getMixins() { return null; }
    @Override public void preApply(String t, ClassNode c, String m, IMixinInfo i) {}
    @Override public void postApply(String t, ClassNode c, String m, IMixinInfo i) {}
}
