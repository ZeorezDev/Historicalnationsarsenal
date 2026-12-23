package dev.zeorez.historicalnationsarsenal.crew;

import mcinterface1201.WrapperItemStack;
import minecrafttransportsimulator.entities.instances.EntityInventoryContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.ItemStackHandler;
import java.lang.reflect.*;

/** MTS 23.0.0 exposes IWrapperItemStack but keeps the Minecraft backing stack package-private. */
public final class TruckHold extends ItemStackHandler {
    private final EntityInventoryContainer box;
    private final Constructor<WrapperItemStack> wrap;
    private TruckHold(EntityInventoryContainer box)throws ReflectiveOperationException{
        super(box.getSize());this.box=box;
        var field=WrapperItemStack.class.getDeclaredField("stack");field.setAccessible(true);
        wrap=WrapperItemStack.class.getDeclaredConstructor(ItemStack.class);wrap.setAccessible(true);
        for(int i=0;i<getSlots();i++)stacks.set(i,((ItemStack)field.get(box.getStack(i))).copy());
    }
    public static TruckHold of(EntityInventoryContainer box){
        try{return new TruckHold(box);}catch(ReflectiveOperationException|RuntimeException e){return null;}
    }
    @Override public int getSlotLimit(int slot){return box.getStackSize();}
    @Override protected void onContentsChanged(int i){
        try{box.setStack(wrap.newInstance(stacks.get(i).copy()),i);}
        catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
    }
}
