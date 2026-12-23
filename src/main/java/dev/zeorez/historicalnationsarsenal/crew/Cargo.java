package dev.zeorez.historicalnationsarsenal.crew;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.*;
import java.util.function.Predicate;

/** One physical stack per service pulse. Simulate the destination before debiting the source. */
public final class Cargo {
    public static int move(IItemHandler from,IItemHandler to,Predicate<ItemStack> allowed){
        boolean pending=false;
        for(int slot=0;slot<Math.min(256,from.getSlots());slot++){
            ItemStack sample=from.extractItem(slot,64,true);
            if(sample.isEmpty()||!allowed.test(sample))continue;
            pending=true;
            int count=sample.getCount()-ItemHandlerHelper.insertItemStacked(to,sample.copy(),true).getCount();
            if(count<=0)continue;
            ItemStack debit=from.extractItem(slot,count,false);
            if(debit.isEmpty())continue;
            int taken=debit.getCount();
            ItemStack leftover=ItemStack.isSameItemSameTags(sample,debit)?
                ItemHandlerHelper.insertItemStacked(to,debit,false):debit;
            int moved=taken-leftover.getCount();
            if(!leftover.isEmpty()&&!from.insertItem(slot,leftover,false).isEmpty())
                throw new IllegalStateException("Non-reversible item handler");
            return moved==0?-1:moved;
        }
        return pending?-1:0;
    }
    private static boolean manned(Fleet.Trip t,Vehicle v){
        var roles=v.roles();
        for(var m:t.crew.values())if(m.seat()<roles.size()&&roles.get(m.seat()).equals("cargohand")
            &&((ServerLevel)v.body().level()).getEntity(m.entity()) instanceof net.minecraft.world.entity.Mob mob&&v.aboard(mob,m.seat()))return true;
        return false;
    }
    static String service(Fleet.Trip t,Vehicle v,Fleet.Stop s,boolean fish){
        ServerLevel level=(ServerLevel)v.body().level();
        var pos=s.store();
        var hold=v.hold();
        if(pos==null||hold==null||v.speed()>.04||v.distance(s.pos().getCenter())>v.radius()+1
            ||!pos.closerToCenterThan(v.body().position(),v.range()+5)
            ||!Personnel.permits(level,pos,t.actor,true))return "storage";
        var be=level.getBlockEntity(pos);
        var state=level.getBlockState(pos);
        if(state.hasProperty(net.minecraft.world.level.block.ChestBlock.TYPE)
                &&state.getValue(net.minecraft.world.level.block.ChestBlock.TYPE)!=net.minecraft.world.level.block.state.properties.ChestType.SINGLE)
            return "storage";
        if(be==null||be instanceof net.minecraft.world.level.block.entity.BaseContainerBlockEntity container
                &&container.saveWithoutMetadata().contains("Lock"))return "storage";
        var store=be.getCapability(ForgeCapabilities.ITEM_HANDLER).resolve().orElse(null);
        if(store==null)return "storage";
        boolean load=!fish&&s.policy()==Fleet.Policy.LOAD;
        int n=load?move(store,hold,x->true):move(hold,store,x->!fish||Fishery.species(x)>=0);
        if(n>0&&manned(t,v)){   // a cargo operator at the winches handles a second stack in the same pulse
            int more=load?move(store,hold,x->true):move(hold,store,x->!fish||Fishery.species(x)>=0);
            if(more>0)n+=more;
        }
        if(n>0){
            t.record(load?-n:n);be.setChanged();t.timer+=n;return "";
        }
        if(n<0&&!load)return "full";
        if(!load&&t.timer>0)t.deliveries++;
        return "done";
    }
}
