package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.jsondefs.JSONAnimatedObject;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.*;
import net.minecraft.tags.*;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.*;
import org.joml.Vector3f;
import java.util.*;

/**
 * Local ride of the wheeled vehicles and crawlers of every HNA pack (0.13.0): the body rides on its springs, leans out of
 * bends, squats and dives, and the tyres are heard and seen on the surface they really stand on. Nothing here is
 * authoritative; the definitions scale the values to the class of vehicle. Only vehicles near the player are computed.
 */
final class RideVisuals {
    private RideVisuals() {}
    static final double NEAR=72;
    private static final Map<EntityVehicleF_Physics,Ride> rides=new WeakHashMap<>();
    private static final Map<String,Boolean> bogies=new HashMap<>();
    private static final DustParticleOptions DUST=new DustParticleOptions(new Vector3f(.62f,.55f,.43f),1.7f);
    private static final class Ride {
        double forward,rise,pitch,pitchV,roll,rollV,heave,heaveV,bump,road,rough,wet,skid,bogie;
        boolean active;
    }

    static void clear(){rides.clear();}

    static void tick(Minecraft mc,EntityVehicleF_Physics v){
        boolean near=mc.player.distanceToSqr(v.position.x,v.position.y,v.position.z)<NEAR*NEAR;
        var r=rides.get(v);
        if(!near&&(r==null||!r.active))return;
        if(r==null)rides.put(v,r=new Ride());
        if(!near){r.active=false;publish(v,new Ride());return;}
        r.active=true;

        double yaw=Math.toRadians(v.orientation.angles.y);
        double dx=v.position.x-v.prevPosition.x,dy=v.position.y-v.prevPosition.y,dz=v.position.z-v.prevPosition.z;
        double forward=dz*Math.cos(yaw)+dx*Math.sin(yaw);
        double turn=Math.toRadians(Mth.wrapDegrees(v.orientation.angles.y-v.prevOrientation.angles.y));
        if(Math.abs(forward)>2||Math.abs(dy)>2){forward=0;dy=0;turn=0;}      // spawned or moved by command
        double gain=Mth.clamp(forward-r.forward,-.02,.02),jolt=Mth.clamp(dy-r.rise,-.12,.12);
        r.forward=forward;r.rise=dy;

        // damped springs: the body lags the wheels, then settles
        double noise=r.rough*(mc.level.random.nextDouble()-.5);
        r.pitchV+=.13*(Mth.clamp(-gain*170,-1.2,1.5)-r.pitch)-.40*r.pitchV+noise*.10;
        r.rollV+=.12*(Mth.clamp(turn*forward*120,-1.5,1.5)-r.roll)-.38*r.rollV+noise*.12;
        r.heaveV+=-.20*r.heave-.36*r.heaveV-jolt*.30+noise*.004;
        r.pitch=Mth.clamp(r.pitch+r.pitchV,-1.6,1.6);
        r.roll=Mth.clamp(r.roll+r.rollV,-1.6,1.6);
        r.heave=Mth.clamp(r.heave+r.heaveV,-.04,.04);
        r.bump=Math.max(r.bump*.6,Math.abs(jolt)/.07);

        double speed=Math.abs(forward),share=Mth.clamp(speed/.42,0,1);
        var ground=BlockPos.containing(v.position.x,v.position.y-.2,v.position.z);
        var block=mc.level.getBlockState(ground);
        boolean water=mc.level.getFluidState(ground.above()).is(FluidTags.WATER)||block.getFluidState().is(FluidTags.WATER);
        boolean mud=block.is(Blocks.MUD)||block.is(Blocks.MUDDY_MANGROVE_ROOTS);
        boolean rain=mc.level.isRainingAt(ground.above(2));
        boolean soft=mud||block.is(BlockTags.DIRT)||block.is(BlockTags.SAND)||block.is(Blocks.GRAVEL)||block.is(Blocks.FARMLAND)
                ||block.is(Blocks.SNOW_BLOCK)||block.is(Blocks.DIRT_PATH);
        boolean down=v.groundDeviceCollective.isAnythingOnGround();
        r.road=ease(r.road,down?share*(soft?.35:1):0);
        r.rough=ease(r.rough,down&&soft?share*(block.is(Blocks.DIRT_PATH)?.45:1):0);
        r.wet=ease(r.wet,down&&(water||mud||rain)?share*(rain&&!water&&!mud?.55:1):0);
        r.skid=ease(r.skid,down&&!soft&&speed>.09&&(v.slipping||v.brakeVar.currentValue>.8&&gain<-.006)?share:0);

        if(v.towedByConnection!=null&&v.towedByConnection.towingVehicle!=null&&bogie(v))
            r.bogie+=.25*(Mth.clamp(Mth.wrapDegrees(v.towedByConnection.towingVehicle.orientation.angles.y-v.orientation.angles.y)*.35,-9,9)-r.bogie);
        else r.bogie*=.8;
        publish(v,r);
        if(down&&speed>.03)particles(mc,v,speed,soft,mud,water,rain);
    }

    private static double ease(double a,double b){double n=a+.3*(b-a);return n<.004?0:n;}

    private static boolean bogie(EntityVehicleF_Physics v){
        return bogies.computeIfAbsent(v.definition.packID+v.definition.systemName,k->{
            if(v.definition.rendering==null||v.definition.rendering.animatedObjects==null)return false;
            for(Object o:v.definition.rendering.animatedObjects)if(o instanceof JSONAnimatedObject a&&a.animations!=null)
                for(var m:a.animations)if("hna_bogie".equals(m.variable))return true;
            return false;
        });
    }

    private static void publish(EntityVehicleF_Physics v,Ride r){
        TankVisuals.set(v,"heave",r.heave);
        TankVisuals.set(v,"pitch",r.pitch);
        TankVisuals.set(v,"roll",r.roll);
        TankVisuals.set(v,"towed",v.towedByConnection!=null?1:0);
        if(!"hna_gb".equals(v.definition.packID))return;       // the older packs have no tyre sounds
        TankVisuals.set(v,"road",r.road);
        TankVisuals.set(v,"rough",r.rough);
        TankVisuals.set(v,"wet",r.wet);
        TankVisuals.set(v,"skid",r.skid);
        TankVisuals.set(v,"bump",r.bump);
        TankVisuals.set(v,"bogie",r.bogie);
        TankVisuals.set(v,"implement",r.active&&Math.abs(r.forward)>.02&&v.getOrCreateVariable("implement_down").isActive?1:0);
    }

    private static void particles(Minecraft mc,EntityVehicleF_Physics v,double speed,boolean soft,boolean mud,boolean water,boolean rain){
        int quality=HnaConfig.EFFECTS.get();
        if(quality<=0||(mc.player.tickCount+v.uniqueUUID.hashCode())%(4-quality)!=0
                ||mc.player.distanceToSqr(v.position.x,v.position.y,v.position.z)>44*44)return;
        PartGroundDevice wheel=null;int n=0;
        var random=mc.level.random;
        for(Object o:v.allParts)if(o instanceof PartGroundDevice g&&g.fakePart!=g&&g.placementDefinition.pos.z<.1&&random.nextInt(++n)==0)wheel=g;
        if(wheel==null)return;
        double x=wheel.position.x,z=wheel.position.z,y=v.position.y+.08;
        var at=BlockPos.containing(x,v.position.y-.2,z);
        var state=mc.level.getBlockState(at);
        if(water||mc.level.getFluidState(at.above()).is(FluidTags.WATER)){
            for(int i=0;i<2+quality;i++)mc.level.addParticle(ParticleTypes.SPLASH,x+random.nextGaussian()*.18,y+.1,z+random.nextGaussian()*.18,0,.1+speed*.4,0);
            return;
        }
        if(state.isAir())return;
        if(rain||mud){
            mc.level.addParticle(soft?new BlockParticleOption(ParticleTypes.BLOCK,Blocks.MUD.defaultBlockState()):ParticleTypes.SPLASH,x,y,z,0,.12+speed*.25,0);
            return;
        }
        if(!soft)return;
        mc.level.addParticle(new BlockParticleOption(ParticleTypes.BLOCK,state),x,y,z,0,.05+speed*.15,0);
        if(quality>1&&speed>.12&&!state.is(Blocks.SNOW_BLOCK)&&!state.is(Blocks.GRASS_BLOCK))
            mc.level.addParticle(DUST,x+random.nextGaussian()*.15,y+.12,z+random.nextGaussian()*.15,0,.02,0);
    }
}
