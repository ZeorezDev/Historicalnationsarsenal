package dev.zeorez.historicalnationsarsenal.mixin.mts;

import dev.zeorez.historicalnationsarsenal.compat.mts.MtsVehicles;
import minecrafttransportsimulator.entities.components.AEntityE_Interactable;
import minecrafttransportsimulator.mcinterface.AWrapperWorld;
import minecrafttransportsimulator.mcinterface.IWrapperPlayer;
import minecrafttransportsimulator.packets.instances.PacketEntityInteract;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Every right-click a player makes on an MTS vehicle or part (seats, storage, doors, parts, tools) passes here on the server. */
@Mixin(value = PacketEntityInteract.class, remap = false)
public abstract class PacketEntityInteractMixin {
    @Shadow @Final private boolean leftClick;
    @Shadow @Final private boolean rightClick;

    @Inject(method = "handle(Lminecrafttransportsimulator/mcinterface/AWrapperWorld;Lminecrafttransportsimulator/entities/components/AEntityE_Interactable;Lminecrafttransportsimulator/mcinterface/IWrapperPlayer;)Z",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void hna$ownership(AWrapperWorld world, AEntityE_Interactable<?> entity, IWrapperPlayer player,
                               CallbackInfoReturnable<Boolean> cir) {
        if (!world.isClient() && !MtsVehicles.allowInteract(entity, player, rightClick, leftClick)) cir.setReturnValue(false);
    }
}
