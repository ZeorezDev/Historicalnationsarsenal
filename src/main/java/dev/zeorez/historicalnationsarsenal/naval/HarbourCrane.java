package dev.zeorez.historicalnationsarsenal.naval;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;

/** Portal head on a structural quay. The 5x5 foundation and open overhead space are verified at use. */
public final class HarbourCrane extends BaseEntityBlock {
    public HarbourCrane() {
        super(Properties.of().strength(4).sound(SoundType.METAL).noOcclusion());
        registerDefaultState(defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING,Direction.SOUTH));
    }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> b) {
        b.add(BlockStateProperties.HORIZONTAL_FACING);
    }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) {
        return defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING,c.getHorizontalDirection());
    }
    @Override public RenderShape getRenderShape(BlockState state) {return RenderShape.ENTITYBLOCK_ANIMATED;}
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state) {return new Hoist(pos,state);}

    public static final class Hoist extends BlockEntity {
        public long lastLift=-100;
        public Hoist(BlockPos pos,BlockState state) {super(NavalRegistry.HOIST.get(),pos,state);}
        @Override public AABB getRenderBoundingBox() {return new AABB(worldPosition).inflate(8,12,8);}
        @Override public boolean triggerEvent(int id,int arg) {
            if(id!=1 || level==null) return super.triggerEvent(id,arg);
            lastLift=level.getGameTime();
            return true;
        }
    }
}
