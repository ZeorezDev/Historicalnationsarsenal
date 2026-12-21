package dev.zeorez.historicalnationsarsenal.mixin.mts;

import mcinterface1201.BuilderEntityLinkedSeat;
import mcinterface1201.WrapperEntity;
import minecrafttransportsimulator.entities.instances.PartSeat;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraftforge.registries.ForgeRegistries;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Tall villager-shaped workers extend TamableAnimal. MTS would otherwise use its small-animal offset. */
@Mixin(value=WrapperEntity.class,remap=false)
abstract class WorkerSeatMixin {
    @Shadow @Final protected Entity entity;
    @Inject(method="getSeatOffset",at=@At("RETURN"),cancellable=true)
    private void hna$seat(CallbackInfoReturnable<Double> result){
        if(!(entity instanceof Mob)||!(entity.getVehicle() instanceof BuilderEntityLinkedSeat link)
            ||!(link.entity instanceof PartSeat seat)||seat.vehicleOn==null||!(seat.vehicleOn.definition.packID.equals("hna_de")||seat.vehicleOn.definition.packID.equals("hna_su"))
            ||seat.definition.seat.standing)return;
        var id=ForgeRegistries.ENTITY_TYPES.getKey(entity.getType());
        if(id!=null&&(id.getNamespace().equals("workers")||id.getNamespace().equals("recruits")))
            result.setReturnValue(Math.min(-.703125,.82-entity.getBbHeight()));
    }
}
