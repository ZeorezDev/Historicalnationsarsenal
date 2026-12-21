package dev.zeorez.historicalnationsarsenal.mixin.mts;

import dev.zeorez.historicalnationsarsenal.compat.mts.MtsVehicles;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import minecrafttransportsimulator.items.instances.ItemVehicle;
import minecrafttransportsimulator.mcinterface.AWrapperWorld;
import minecrafttransportsimulator.mcinterface.IWrapperNBT;
import minecrafttransportsimulator.mcinterface.IWrapperPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A vehicle built with a placing player was just placed from its item: register it to that player. */
@Mixin(value = EntityVehicleF_Physics.class, remap = false)
public abstract class EntityVehicleMixin {
    @Inject(method = "<init>", at = @At("RETURN"), remap = false)
    private void hna$placed(AWrapperWorld world, IWrapperPlayer placingPlayer, ItemVehicle item, IWrapperNBT data, CallbackInfo ci) {
        MtsVehicles.onPlaced((EntityVehicleF_Physics) (Object) this, placingPlayer);
    }
}
