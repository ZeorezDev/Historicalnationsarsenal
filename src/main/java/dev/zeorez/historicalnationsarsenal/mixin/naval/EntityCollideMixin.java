package dev.zeorez.historicalnationsarsenal.mixin.naval;

import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import it.unimi.dsi.fastutil.objects.Object2DoubleMap;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Adds the decks, walls and hulls of nearby HNA vessels to an entity's movement collision, and keeps enclosed dry
 * compartments (such as submerged submarine control rooms) free of water drag and drowning while oxygenated.
 */
@Mixin(Entity.class)
public abstract class EntityCollideMixin {
    @Shadow protected Object2DoubleMap<TagKey<Fluid>> fluidHeight;
    @Shadow protected boolean wasTouchingWater;
    @Shadow protected boolean wasEyeInWater;

    @Inject(method = "collide", at = @At("RETURN"), cancellable = true)
    private void hna$vesselDecks(Vec3 wanted, CallbackInfoReturnable<Vec3> cir) {
        Vec3 allowed = cir.getReturnValue();
        Vec3 out = DeckPhysics.collide((Entity) (Object) this, wanted, allowed);
        if (out != allowed) cir.setReturnValue(out);
    }

    @Inject(method = "updateFluidHeightAndDoFluidPushing", at = @At("HEAD"), cancellable = true)
    private void hna$dryCompartmentFluid(TagKey<Fluid> tag, double scale, CallbackInfoReturnable<Boolean> cir) {
        if (tag == FluidTags.WATER && DeckPhysics.inDryCompartment((Entity) (Object) this)) {
            fluidHeight.put(tag, 0.0);
            wasTouchingWater = false;
            cir.setReturnValue(false);
        }
    }

    @Inject(method = "isEyeInFluid", at = @At("HEAD"), cancellable = true)
    private void hna$dryCompartmentEye(TagKey<Fluid> tag, CallbackInfoReturnable<Boolean> cir) {
        if (tag == FluidTags.WATER && DeckPhysics.inDryCompartment((Entity) (Object) this)) {
            wasEyeInWater = false;
            cir.setReturnValue(false);
        }
    }
}
