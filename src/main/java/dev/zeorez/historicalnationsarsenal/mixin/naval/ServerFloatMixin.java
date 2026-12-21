package dev.zeorez.historicalnationsarsenal.mixin.naval;

import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A player standing on a high deck is supported by the vessel, not floating: the flight kick must not trigger. */
@Mixin(ServerGamePacketListenerImpl.class)
public abstract class ServerFloatMixin {
    @Shadow public ServerPlayer player;

    @Inject(method = "noBlocksAround", at = @At("HEAD"), cancellable = true)
    private void hna$onDeck(Entity entity, CallbackInfoReturnable<Boolean> cir) {
        for (NavalVessel v : DeckPhysics.nearby(entity.level(),entity.getX(),entity.getZ()))
            if (v.spec() != null && v.getBoundingBox().inflate(1, 4, 1).contains(entity.position()) && DeckPhysics.aboard(v, v.pose(), entity, 3.0)) {
                cir.setReturnValue(false);
                return;
            }
    }
}
