package dev.zeorez.historicalnationsarsenal.mixin.naval;

import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import net.minecraft.client.Camera;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Clears underwater camera fog and water screen overlay when the camera sits inside an enclosed dry compartment of a
 * submerged submarine or vessel.
 */
@Mixin(Camera.class)
public abstract class CameraFluidMixin {
    @Shadow private boolean initialized;
    @Shadow private BlockGetter level;
    @Shadow private Vec3 position;

    @Inject(method = "getFluidInCamera", at = @At("HEAD"), cancellable = true)
    private void hna$dryCompartmentCamera(CallbackInfoReturnable<FogType> cir) {
        if (initialized && level instanceof Level lv && DeckPhysics.inDryPoint(lv, position.x, position.y, position.z)) {
            cir.setReturnValue(FogType.NONE);
        }
    }
}
