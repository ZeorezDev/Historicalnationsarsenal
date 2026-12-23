package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import net.minecraft.core.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.*;
import net.minecraftforge.fml.common.Mod;
import java.util.Comparator;

/** Physical apron or seaplane dock with a clear 36-block land or water runway. No polling or chunk loading. */
@Mod.EventBusSubscriber(modid=Aviation.ID)
public final class Airfield {
    static boolean permitted(ServerPlayer p,BlockPos b){
        var w=p.serverLevel();
        return w.hasChunkAt(b) && w.getWorldBorder().isWithinBounds(b) && w.mayInteract(p,b)
                && HncBridge.canAssemble(w,b,p.getUUID());
    }
    static boolean strip(ServerPlayer p,BlockPos c,Direction facing){
        var w=p.serverLevel();
        for(int i=0;i<36;i++) for(int j=-3;j<=3;j++){
            var b=c.relative(facing,i).relative(facing.getClockWise(),j);
            if(!permitted(p,b) || !w.getBlockState(b).isFaceSturdy(w,b,Direction.UP)) return false;
            for(int y=1;y<=4;y++) if(!w.getBlockState(b.above(y)).isAir()) return false;
        }
        return true;
    }
    static boolean waterStrip(ServerPlayer p,BlockPos c,Direction facing){
        var w=p.serverLevel();
        for(int i=0;i<36;i++) for(int j=-3;j<=3;j++){
            var b=c.relative(facing,i).relative(facing.getClockWise(),j);
            if(!permitted(p,b) || !w.getFluidState(b).is(FluidTags.WATER) || !w.getFluidState(b.below()).is(FluidTags.WATER))
                return false;
            for(int y=1;y<=4;y++) if(!w.getBlockState(b.above(y)).isAir()) return false;
        }
        return true;
    }
    static boolean service(ServerPlayer p,BlockPos b,BarrelBlockEntity barrel,Aviation.Storch plane) {
        var w=p.serverLevel();
        if(!p.mayBuild() || p.isSpectator() || !barrel.stillValid(p) || !barrel.canOpen(p)
                || !Aviation.mayFly(p,plane) || !permitted(p,b) || !permitted(p,b.below()) || !permitted(p,plane.blockPosition())
                || !plane.parkedSurface() || plane.getEnginePower()>.04 || plane.getDeltaMovement().horizontalDistance()>.06) return false;
        boolean ready=false;
        for(var dir:Direction.Plane.HORIZONTAL) {
            if(strip(p,b.below().relative(dir,2),dir)
                    || plane.frame().seaplane() && (waterStrip(p,b.below().relative(dir,2),dir) || waterStrip(p,b.below(2).relative(dir,2),dir))){
                ready=true;break;
            }
        }
        if(!ready) return false;
        var base=w.getBlockState(b.below());
        boolean repair=base.is(Blocks.ANVIL), fuel=base.is(Blocks.BLAST_FURNACE);
        for(int i=0;i<barrel.getContainerSize();i++){
            var item=barrel.getItem(i);
            if(item.isEmpty()) continue;
            if(repair){
                if(!item.is(Items.IRON_INGOT) || plane.getHealth()>=1) continue;
                barrel.removeItem(i,1);
                plane.setHealth(Math.min(1,plane.getHealth()+.2f));
                return true;
            }
            for(var slot:plane.getInventoryDescription().getSlots(fuel?"boiler":"inventory")){
                int n=slot.index();
                if(plane.getItem(n).isEmpty() && plane.canPlaceItem(n,item)){
                    plane.setItem(n,barrel.removeItem(i,Math.min(item.getMaxStackSize(),64)));
                    return true;
                }
            }
        }
        return false;
    }
    @SubscribeEvent(priority=EventPriority.LOWEST)
    public static void use(PlayerInteractEvent.RightClickBlock e){
        if(e.getHand()!=InteractionHand.MAIN_HAND || !e.getItemStack().is(Items.STICK)
                || e.getUseBlock()==Event.Result.DENY || e.getUseItem()==Event.Result.DENY
                || !(e.getLevel().getBlockEntity(e.getPos()) instanceof BarrelBlockEntity barrel)) return;
        var b=e.getPos();
        var base=e.getLevel().getBlockState(b.below());
        if(!base.is(Blocks.BLAST_FURNACE) && !base.is(Blocks.ANVIL) && !base.is(Blocks.GOLD_BLOCK)) return;
        e.setCancellationResult(InteractionResult.SUCCESS);
        e.setCanceled(true);
        if(e.getEntity() instanceof ServerPlayer p){
            double radius=18;
            boolean ok=p.serverLevel().getEntitiesOfClass(Aviation.Storch.class,new AABB(b).inflate(radius,6,radius))
                    .stream().min(Comparator.comparingDouble(v->v.distanceToSqr(p))).filter(v->service(p,b,barrel,v)).isPresent();
            p.displayClientMessage(Component.translatable(ok?"hna.flight.service":"hna.flight.service_missing"),true);
        }
    }
}
