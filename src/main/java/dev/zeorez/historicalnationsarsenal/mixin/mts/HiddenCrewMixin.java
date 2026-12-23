package dev.zeorez.historicalnationsarsenal.mixin.mts;

import dev.zeorez.historicalnationsarsenal.client.CrewVisuals;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Leaves out riders inside closed armour before MTS starts to place them. */
@Mixin(EntityRenderDispatcher.class)
public abstract class HiddenCrewMixin {
    @Inject(method="shouldRender",at=@At("HEAD"),cancellable=true)
    private <E extends Entity> void hna$hideCrew(E e,Frustum f,double x,double y,double z,CallbackInfoReturnable<Boolean> done) {
        if (e.getVehicle()!=null && CrewVisuals.hidden(e)) done.setReturnValue(false);
    }
}
