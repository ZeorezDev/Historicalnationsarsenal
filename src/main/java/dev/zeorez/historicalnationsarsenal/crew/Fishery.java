package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.*;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.item.*;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.storage.loot.*;
import net.minecraft.world.level.storage.loot.parameters.*;
import net.minecraftforge.items.ItemHandlerHelper;
import static dev.zeorez.historicalnationsarsenal.crew.CrewConfig.*;

public final class Fishery {
    static final Item[] TYPES={Items.COD,Items.SALMON,Items.TROPICAL_FISH,Items.PUFFERFISH};
    static boolean allowsBiome(boolean warm,boolean cold,int species){
        return species>=0&&species<4&&(warm||species!=2)&&(!cold||species!=3)&&(!warm||species!=1);
    }
    public static int species(ItemStack s){
        for(int i=0;i<4;i++)if(s.is(TYPES[i]))return i;
        return -1;
    }
    static String area(String dim,BlockPos p){
        return dim+"/"+(p.getX()>>6)+"/"+(p.getZ()>>6);
    }
    static String area(NavalVessel v){
        return area(v.level().dimension().location().toString(),v.blockPosition());
    }
    static double productivityAt(Fleet f,String dim,BlockPos p,long gameTime){
        long debt=f.pressure.getLong(area(dim,p))-gameTime;
        return Math.max(.1,1-Math.max(0,debt)/(double)RECOVERY.get());
    }
    static double productivity(Fleet f,NavalVessel v){
        return productivityAt(f,v.level().dimension().location().toString(),v.blockPosition(),v.level().getGameTime());
    }
    static boolean water(NavalVessel v){
        if(v.flag(NavalVessel.DOCKED)||v.flag(NavalVessel.SINKING)||!v.flag(NavalVessel.ANCHORED)||Math.abs(v.speed())>.01)return false;
        var level=v.level();int r=AREA.get();
        var start=BlockPos.containing(v.getX(),v.getY()-.65,v.getZ());
        for(int x=-r;x<=r;x+=2)for(int z=-r;z<=r;z+=2){
            BlockPos p=start.offset(x,0,z);
            if(!level.hasChunkAt(p))return false;
            for(int i=0;i<DEPTH.get();i++){
                var b=p.below(i);
                if(!level.getFluidState(b).is(FluidTags.WATER)||!level.getBlockState(b).getCollisionShape(level,b).isEmpty())return false;
            }
        }
        return true;
    }
    static boolean full(Sea ship){
        int count=0;boolean room=false;
        var inv=ship.body().cargo();
        for(int i=0;i<inv.getContainerSize();i++){
            ItemStack st=inv.getItem(i);
            if(species(st)>=0)count+=st.getCount();
            if(st.isEmpty()||species(st)>=0&&st.getCount()<st.getMaxStackSize())room=true;
        }
        return !room||count>=CAP.get();
    }
    static boolean reserve(Sea ship,Fleet.Trip t){
        double distance=0;
        var p=ship.body().position();
        for(int i=Math.min(t.leg,t.stops.size()-1);i>=0;i--){
            var b=t.stops.get(i).pos().getCenter();
            distance+=b.subtract(p).horizontalDistance();p=b;
        }
        return ship.fuel()<(distance/.075+160)*ship.body().spec().burn();
    }
    static void cycle(Fleet fleet,Fleet.Trip t,Sea ship,int hands){
        var v=ship.body();
        var world=(ServerLevel)v.level();
        int period=PERIOD.get(),phase=t.timer%period;
        if(phase<5||phase>=period-40&&phase<period-35)
            world.playSound(null,v.blockPosition(),dev.zeorez.historicalnationsarsenal.naval.NavalRegistry.sound("winch"),SoundSource.BLOCKS,1.2f,1);
        v.net(Math.min(1,Math.min(phase,period-phase)/40f));
        var at=v.pose().toWorld(0,.05,-9.25*v.spec().rig().scale()+v.spec().rig().z());
        world.sendParticles(phase>period-40?ParticleTypes.DRIPPING_WATER:ParticleTypes.SPLASH,at.x,at.y,at.z,5,.65,.1,.28,.04);
        if(phase<period-40||phase>=period-35)return;
        if(world.random.nextDouble()>=Math.min(1,RATE.get()*.01*productivity(fleet,v)*(1+.25*hands)))return;
        var biome=world.getBiome(v.blockPosition());
        boolean warm=biome.is(Biomes.WARM_OCEAN)||biome.is(Biomes.LUKEWARM_OCEAN)||biome.is(Biomes.DEEP_LUKEWARM_OCEAN);
        boolean cold=biome.value().coldEnoughToSnow(v.blockPosition())||biome.is(Biomes.COLD_OCEAN)||biome.is(Biomes.DEEP_COLD_OCEAN);
        var loot=world.getServer().getLootData().getLootTable(BuiltInLootTables.FISHING_FISH);
        var ctx=new LootParams.Builder(world).withParameter(LootContextParams.ORIGIN,at)
            .withParameter(LootContextParams.TOOL,new ItemStack(Items.FISHING_ROD))
            .withParameter(LootContextParams.THIS_ENTITY,v).create(LootContextParamSets.FISHING);
        for(int roll=0;roll<=hands&&!full(ship);roll++){
            for(var item:loot.getRandomItems(ctx)){
                int i=species(item);
                if(!allowsBiome(warm,cold,i))continue;
                if(i==0&&world.random.nextDouble()<(warm?.85:cold?.45:0))continue;
                var fish=new ItemStack(TYPES[i]);
                if(!ItemHandlerHelper.insertItemStacked(ship.hold(),fish,false).isEmpty())continue;
                t.caught[i]++;
                long now=world.getGameTime();String key=area(v);
                fleet.pressure.putLong(key,Math.min(now+RECOVERY.get(),Math.max(now,fleet.pressure.getLong(key))+RECOVERY.get()/40));
                world.sendParticles(new ItemParticleOption(ParticleTypes.ITEM,fish),at.x,at.y+.4,at.z,6,.32,.2,.14,.09);
                world.playSound(null,v.blockPosition(),SoundEvents.FISHING_BOBBER_SPLASH,SoundSource.NEUTRAL,1,.85f);
            }
        }
    }
}
