package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.industry.FactoryLine;
import dev.zeorez.historicalnationsarsenal.network.ProductionRequest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.UUID;

/** A surveyed, player-built quay. The real barrel is both the manifest and the warehouse. */
@Mod.EventBusSubscriber(modid="historical_nations_arsenal")
public final class Shipyard {
    private Shipyard() {}
    static final String KEY="HnaHarbour";
    static boolean tell(ServerPlayer p,String key,Object...args) {
        p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.yard."+key,args),true);
        return false;
    }

    static boolean solid(ServerLevel level,BlockPos pos) {
        return level.isLoaded(pos) && level.getBlockState(pos).isFaceSturdy(level,pos,Direction.UP);
    }

    // The pier can be broader, longer or asymmetric. A 5+ block mast, transverse jib and suspended chain mark the crane.
    static boolean quay(ServerLevel level,BlockPos at,Direction sea,int width,int length) {
        Direction cross=sea.getClockWise();
        for(int x=-width;x<=width;x++) if(!solid(level,at.relative(cross,x).below())) return false;
        for(int side:new int[]{-1,1}) {
            BlockPos edge=at.relative(cross,width*side);
            for(int z=1;z<=length;z++) if(!solid(level,edge.relative(sea,z).below())) return false;
        }
        var base=at.relative(sea.getOpposite(),3);
        if(level.isLoaded(base) && level.getBlockEntity(base) instanceof HarbourCrane.Hoist
                && level.getBlockState(base).getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING)==sea) {
            for(int x=-2;x<=2;x++) for(int z=-2;z<=2;z++)
                if(!solid(level,base.offset(x,-1,z))) return false;
            for(int y=1;y<=11;y++) for(int z=-3;z<=7;z++) {
                var point=base.above(y).relative(sea,z);
                if(!level.isLoaded(point) || !level.getBlockState(point).isAir()) return false;
            }
            return true;
        }
        BlockPos mast=at.relative(sea.getOpposite());
        for(int h=0;h<=14;h++) {
            if(!solid(level,mast.above(h))) return false;
            if(h<5) continue;
            for(int side:new int[]{-1,1}) {
                for(int reach=1;reach<=10;reach++) {
                    BlockPos jib=mast.above(h).relative(cross,side*reach);
                    if(!solid(level,jib)) break;
                    if(reach>=4 && level.getBlockState(jib.below()).is(Blocks.CHAIN)
                            && level.getBlockState(jib.below(2)).is(Blocks.CHAIN)) return true;
                }
            }
        }
        return false;
    }

    @SubscribeEvent public static void service(PlayerInteractEvent.RightClickBlock event) {
        if(event.getHand()!=InteractionHand.MAIN_HAND || !event.getEntity().isShiftKeyDown()) return;
        ItemStack tool=event.getItemStack();
        if(!(tool.is(Items.COMPASS) || tool.is(Items.PAPER) || tool.is(Items.BOOK) ||
             tool.is(Items.COAL) || tool.is(Items.IRON_INGOT) || tool.is(Items.BELL))) return;
        if(!(event.getLevel().getBlockEntity(event.getPos()) instanceof BarrelBlockEntity store)) return;
        var tag=store.getPersistentData();
        if(!tool.is(Items.COMPASS) && !tag.hasUUID(KEY)) return;
        event.setCanceled(true);
        event.setCancellationResult(InteractionResult.SUCCESS);
        if(!(event.getEntity() instanceof ServerPlayer p)) return;
        var level=p.serverLevel();
        var at=event.getPos();
        UUID factory=ProductionRequest.installed ? FactoryLine.dockAccess(p,at,null) : null;
        if(factory==null) {tell(p,"permission");return;}
        Direction sea=tool.is(Items.COMPASS)?p.getDirection():Direction.from2DDataValue(tag.getInt(KEY+"Facing"));
        if(!quay(level,at,sea,4,0)) {tell(p,"crane");return;}
        if(tool.is(Items.COMPASS)) {
            tag.putUUID(KEY,factory);
            tag.putInt(KEY+"Facing",sea.get2DDataValue());
            store.setChanged();
            tell(p,"registered");
            return;
        }
        if(!tag.getUUID(KEY).equals(factory)) {tell(p,"permission");return;}
        NavalVessel vessel=null;
        double best=Double.MAX_VALUE;
        for(var v:DeckPhysics.vessels(level)) {
            if(v.isRemoved() || v.spec()==null || v.flag(NavalVessel.SINKING) || !v.flag(NavalVessel.DOCKED)
                || Math.abs(v.speed())>.01 || v.depth()>1) continue;
            Vec3 local=v.pose().toLocal(at.getX()+.5,at.getY(),at.getZ()+.5);
            double dist=Math.hypot(Math.max(0,Math.abs(local.x)-v.spec().beam()/2),
                Math.max(0,Math.abs(local.z)-v.spec().length()/2));
            if(Math.abs(local.y)<4 && dist<=6 && dist<best) {best=dist;vessel=v;}
        }
        if(vessel==null) {tell(p,"docked");return;}
        if(tool.is(Items.BELL)) {
            if(!solid(level,at.below())) return;
            if(!vessel.boardFromQuay(p)) tell(p,"full");
            return;
        }
        if(!vessel.mayCommand(p)) {tell(p,"permission");return;}
        int moved=0;
        if(tool.is(Items.COAL) || tool.is(Items.IRON_INGOT)) {
            boolean repair=tool.is(Items.IRON_INGOT);
            for(int i=0;i<store.getContainerSize();i++) {
                var stack=store.getItem(i);
                if(!stack.is(tool.getItem())) continue;
                if(repair && vessel.health()<vessel.spec().health())
                    vessel.setHealthForAdmin((float)Math.min(vessel.spec().health(),vessel.health()+vessel.spec().health()*.05));
                else if(!repair && vessel.fuel()+800<=vessel.spec().fuelCapacity()) vessel.setFuelForAdmin(vessel.fuel()+800);
                else break;
                store.removeItem(i,1);
                moved=1;
                break;
            }
        } else moved=transfer(store,vessel.cargo(),tool.is(Items.PAPER));
        BlockPos base=at.relative(sea.getOpposite(),3);
        if(moved>0 && level.getBlockEntity(base) instanceof HarbourCrane.Hoist)
            level.blockEvent(base,NavalRegistry.CRANE.get(),1,0);
        if(moved>0) level.playSound(null,at,net.minecraft.sounds.SoundEvents.CHAIN_PLACE,net.minecraft.sounds.SoundSource.BLOCKS,1,.7f);
        tell(p,"moved",moved);
    }

    static int transfer(BarrelBlockEntity store,SimpleContainer hold,boolean loading) {
        net.minecraft.world.Container from=loading?store:hold,to=loading?hold:store;
        for(int i=0;i<from.getContainerSize();i++) {
            ItemStack src=from.getItem(i);
            if(src.isEmpty()) continue;
            for(int j=0;j<to.getContainerSize();j++) {
                ItemStack dst=to.getItem(j);
                if(!to.canPlaceItem(j,src) || !dst.isEmpty() && !ItemStack.isSameItemSameTags(src,dst)) continue;
                int count=Math.min(src.getCount(),Math.min(src.getMaxStackSize(),to.getMaxStackSize())-dst.getCount());
                if(count<=0) continue;
                ItemStack taken=from.removeItem(i,count);
                if(dst.isEmpty()) to.setItem(j,taken); else dst.grow(taken.getCount());
                from.setChanged();
                to.setChanged();
                return count;
            }
        }
        return 0;
    }

    static int steel(HullSpec s) {return (int)Math.ceil(s.length()*s.beam()/12);}
    static int timber(HullSpec s) {return (int)Math.ceil(s.length()/3);}
    static int width(HullSpec s) {return Math.max(4,(int)Math.ceil(s.launchBeam()/2)+1);}
    static boolean materials(BarrelBlockEntity store,HullSpec s) {
        return store.countItem(Items.IRON_BLOCK)>=steel(s) && store.countItem(Items.OAK_LOG)>=timber(s);
    }
    static void consume(BarrelBlockEntity store,Item item,int count) {
        for(int i=0;i<store.getContainerSize() && count>0;i++)
            if(store.getItem(i).is(item)) count-=store.removeItem(i,count).getCount();
        store.setChanged();
    }
    static boolean ready(ServerPlayer p,BarrelBlockEntity store,HullSpec s,Direction sea,ItemStack kit) {
        var level=p.serverLevel();
        BlockPos at=store.getBlockPos();
        var data=store.getPersistentData();
        UUID factory=ProductionRequest.installed ? FactoryLine.dockAccess(p,at,s.id()+"_kit") : null;
        if(factory==null || !data.hasUUID(KEY) || !factory.equals(data.getUUID(KEY))
            || data.getInt(KEY+"Facing")!=sea.get2DDataValue()) return tell(p,"permission");
        int width=width(s), length=(int)Math.ceil(s.length())+3;
        if(!quay(level,at,sea,width,length)) return tell(p,"size",2*width+1,length);
        if(!materials(store,s)) return tell(p,"stock",steel(s),timber(s));
        var job=kit.getOrCreateTag();
        String site=level.dimension().location()+"/"+at.asLong()+"/"+sea+"/"+factory+"/"+p.getUUID();
        long now=level.getGameTime(), duration=20L*(long)Math.ceil(s.length()*3);
        if(!site.equals(job.getString("Yard"))) {
            job.putString("Yard",site);
            job.putLong("Started",now);
        }
        long worked=Math.max(0,now-job.getLong("Started"));
        if(worked<duration) return tell(p,"progress",worked*100/duration,(duration-worked+19)/20);
        for(int x=1-width;x<width;x++) for(int z=2;z<=length;z++)
            if(!FactoryLine.launchArea(p,at.relative(sea,z).relative(sea.getClockWise(),x).below(),factory))
                return tell(p,"permission");
        return true;
    }
}
