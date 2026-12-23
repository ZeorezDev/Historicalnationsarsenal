package dev.zeorez.historicalnationsarsenal.mixin.mts;

import minecrafttransportsimulator.entities.components.AEntityG_Towable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * A trailer that can carry a vehicle must not pick up the tractor that is pulling it. MTS looks for loops only down the
 * chain (what the hitch already tows), so a low loader behind its own lorry could couple to that lorry and lock both.
 */
@Mixin(value = AEntityG_Towable.class, remap = false)
public abstract class TowLoopMixin {
    @Inject(method = "isAlreadyTowing", at = @At("HEAD"), cancellable = true, remap = false)
    private void hna$ownTractor(AEntityG_Towable<?> hitch, AEntityG_Towable<?> hookup, CallbackInfoReturnable<Boolean> cir) {
        var above = hitch;
        for (int i = 0; i < 16 && above.towedByConnection != null; i++) {
            above = above.towedByConnection.towingVehicle;
            if (above == hookup) { cir.setReturnValue(true); return; }
        }
    }
}
