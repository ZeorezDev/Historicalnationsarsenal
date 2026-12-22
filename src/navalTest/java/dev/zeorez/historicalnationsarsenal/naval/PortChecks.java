package dev.zeorez.historicalnationsarsenal.naval;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;

public class PortChecks {
    public static void run(ServerPlayer p,java.util.function.BiConsumer<Boolean,String> test) {
        ServerLevel l=p.serverLevel();
        BlockPos at=new BlockPos(0,-44,-14);
        Direction sea=Direction.SOUTH;
        HullSpec s=HullSpec.get("de_bismarck");
        int w=Shipyard.width(s);
        for(int i=-w;i<=w;i++) for(int z=-5;z<=0;z++)
            l.setBlock(at.offset(i,-1,z),Blocks.STONE_BRICKS.defaultBlockState(),18);
        for(int side:new int[]{-1,1}) for(int z=1;z<=87;z++)
            l.setBlock(at.offset(w*side,-1,z),Blocks.STONE_BRICKS.defaultBlockState(),18);
        l.setBlock(at,Blocks.BARREL.defaultBlockState(),18);
        BlockPos crane=at.north(3);
        l.setBlock(crane,NavalRegistry.CRANE.get().defaultBlockState(),18);
        test.accept(Shipyard.quay(l,at,sea,w,87),"full quay and crane recognized");
        l.setBlock(at.offset(w,-1,7),Blocks.WATER.defaultBlockState(),18);
        test.accept(!Shipyard.quay(l,at,sea,w,87),"broken quay rejected");
        l.setBlock(at.offset(w,-1,7),Blocks.STONE_BRICKS.defaultBlockState(),18);
        var store=(BarrelBlockEntity)l.getBlockEntity(at);
        store.clearContent();
        var hold=new SimpleContainer(1);
        store.setItem(0,new ItemStack(Items.DIAMOND,37));
        hold.setItem(0,new ItemStack(Items.DIAMOND,60));
        test.accept(Shipyard.transfer(store,hold,true)==4 && store.countItem(Items.DIAMOND)==33 && hold.countItem(Items.DIAMOND)==64,"partial stack cargo");
        test.accept(Shipyard.transfer(store,hold,true)==0,"full hold refuses transfer");
        test.accept(Shipyard.transfer(store,hold,false)==31 && store.countItem(Items.DIAMOND)==64 && hold.countItem(Items.DIAMOND)==33,"unload conservation");
        store.clearContent();
        store.setItem(0,new ItemStack(Items.IRON_BLOCK,64));
        store.setItem(1,new ItemStack(Items.IRON_BLOCK,64));
        store.setItem(2,new ItemStack(Items.OAK_LOG,64));
        test.accept(Shipyard.materials(store,s),"multi-stack bill");
        Shipyard.consume(store,Items.IRON_BLOCK,Shipyard.steel(s));
        Shipyard.consume(store,Items.OAK_LOG,Shipyard.timber(s));
        test.accept(store.countItem(Items.IRON_BLOCK)==128-Shipyard.steel(s) && store.countItem(Items.OAK_LOG)==64-Shipyard.timber(s),"exact deductions");
        test.accept(!Shipyard.ready(p,store,s,sea,new ItemStack(NavalRegistry.KITS.get(s.id()).get())),"unregistered yard refused");
        var centre=new net.minecraft.world.phys.Vec3(.5,-44.5,31);
        String problem=NavalKitItem.launchProblem(l,s,centre,0);
        test.accept(problem==null,"large slip clear "+problem);
        l.setBlock(new BlockPos(7,-42,31),Blocks.STONE.defaultBlockState(),18);
        test.accept("obstructed".equals(NavalKitItem.launchProblem(l,s,centre,0)),"side overhang clearance");
        l.setBlock(new BlockPos(7,-42,31),Blocks.AIR.defaultBlockState(),18);
        // every hull in the register can be paid for from the single registered dock barrel and has its kit item
        for(HullSpec h:HullSpec.all().values()) {
            int slots=(Shipyard.steel(h)+63)/64+(Shipyard.timber(h)+63)/64;
            store.clearContent();
            int k=0;
            for(int n=Shipyard.steel(h);n>0;n-=64) store.setItem(k++,new ItemStack(Items.IRON_BLOCK,Math.min(64,n)));
            for(int n=Shipyard.timber(h);n>0;n-=64) store.setItem(k++,new ItemStack(Items.OAK_LOG,Math.min(64,n)));
            boolean paid=slots<=27&&Shipyard.materials(store,h);
            store.removeItem(k-1,1);
            if(!paid||Shipyard.materials(store,h)||NavalRegistry.KITS.get(h.id())==null) test.accept(false,"yard bill "+h.id());
        }
        store.clearContent();
        test.accept(HullSpec.all().size()==93,"yard bills of all hulls");
        l.blockEvent(crane,NavalRegistry.CRANE.get(),1,0);
    }
}
