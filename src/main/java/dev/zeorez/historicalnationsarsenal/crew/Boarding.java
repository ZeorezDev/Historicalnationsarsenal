package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import java.util.*;

/**
 * Physical NPC boarding. A high-priority goal takes the mob's movement away from its own Recruits/Workers AI while an
 * order is active. It walks to standable approach points around the real hull footprint (never the hull centre on the
 * water), splits long trips into reachable legs, opens wooden doors and gates where the vehicle's controller may
 * interact, steers and jumps over small obstacles beside the hull, swims when needed and tries other sides when a leg
 * stalls. Only as a configurable last resort may an NPC that is already near the vehicle climb aboard directly.
 */
public final class Boarding {
    static final class State {
        UUID body,actor;int seat;long seen;
        int age,stale,cooldown,index,direct;double best=Double.MAX_VALUE;
        final List<BlockPos> targets=new ArrayList<>();
        final Set<Long> failed=new HashSet<>();
        final List<BlockPos> doors=new ArrayList<>();
        final Map<Long,Boolean> allowed=new HashMap<>();
    }
    private static final Map<UUID,State> ACTIVE=new HashMap<>();

    /** Refresh a boarding order. Cheap: call it every dispatcher pulse while the NPC is not aboard. */
    static boolean request(Vehicle v,Mob mob,int seat,UUID actor){
        if(v.aboard(mob,seat)){ACTIVE.remove(mob.getUUID());return true;}
        if(!mob.isAlive()||mob.level()!=v.body().level()||mob.level().isClientSide)return false;
        State s=ACTIVE.computeIfAbsent(mob.getUUID(),k->new State());
        if(!v.body().getUUID().equals(s.body)||s.seat!=seat){
            ACTIVE.put(mob.getUUID(),s=new State());
        }
        s.body=v.body().getUUID();s.seat=seat;s.actor=actor;s.seen=mob.level().getGameTime();
        for(var g:mob.goalSelector.getAvailableGoals())if(g.getGoal() instanceof Pilot)return false;
        mob.goalSelector.addGoal(-1,new Pilot(mob));
        return false;
    }
    /** Ticks a stalled boarding may last before the dispatcher reports an obstructed route. */
    static int timeout(){return Math.max(1200,CrewConfig.ASSIST.get()*20+600);}

    static Vec3 closest(AABB box,Vec3 p){
        return new Vec3(Mth.clamp(p.x,box.minX,box.maxX),Mth.clamp(p.y,box.minY,box.maxY),Mth.clamp(p.z,box.minZ,box.maxZ));
    }
    static double gap(AABB box,Vec3 p){
        double dx=Math.max(0,Math.max(box.minX-p.x,p.x-box.maxX)),dz=Math.max(0,Math.max(box.minZ-p.z,p.z-box.maxZ));
        return Math.sqrt(dx*dx+dz*dz);
    }
    /** 0: no, 1: dry footing, 2: water surface the mob can swim at. */
    static int footing(ServerLevel l,BlockPos p){
        if(!l.hasChunkAt(p))return 0;
        BlockState at=l.getBlockState(p),head=l.getBlockState(p.above());
        if(!at.getCollisionShape(l,p).isEmpty()||!head.getCollisionShape(l,p.above()).isEmpty())return 0;
        if(at.getFluidState().is(FluidTags.LAVA)||head.getFluidState().is(FluidTags.LAVA))return 0;
        if(at.getFluidState().is(FluidTags.WATER))return head.getFluidState().isEmpty()?2:0;
        if(!head.getFluidState().isEmpty())return 0;
        BlockPos under=p.below();
        BlockState floor=l.getBlockState(under);
        return !floor.getCollisionShape(l,under).isEmpty()&&!floor.getFluidState().is(FluidTags.LAVA)?1:0;
    }

    static final class Pilot extends Goal {
        final Mob mob;
        Pilot(Mob mob){this.mob=mob;setFlags(EnumSet.of(Flag.MOVE,Flag.JUMP,Flag.LOOK));}
        State state(){
            State s=ACTIVE.get(mob.getUUID());
            if(s!=null&&mob.level().getGameTime()-s.seen>100){ACTIVE.remove(mob.getUUID());return null;}
            return s;
        }
        @Override public boolean canUse(){return !mob.level().isClientSide&&state()!=null;}
        @Override public boolean canContinueToUse(){return canUse();}
        @Override public boolean isInterruptable(){return false;}
        @Override public boolean requiresUpdateEveryTick(){return true;}
        @Override public void stop(){
            mob.getNavigation().stop();
            State s=ACTIVE.get(mob.getUUID());
            if(s!=null)closeDoors(s,true);
        }
        @Override public void tick(){
            State s=state();
            if(s==null||!(mob.level() instanceof ServerLevel l))return;
            Vehicle v=Vehicle.Adapters.find(l.getEntity(s.body));
            if(v==null)return;
            if(v.aboard(mob,s.seat)){finish(s);return;}
            s.age++;
            if(mob.isPassenger()&&mob.getVehicle()!=v.body())mob.stopRiding();
            if(mob.isInWater()&&mob.getFluidHeight(FluidTags.WATER)>mob.getFluidJumpThreshold())mob.getJumpControl().jump();
            AABB hull=v.footprint();
            Vec3 near=closest(hull,mob.position());
            double gap=gap(hull,mob.position());
            if(v.speed()>.035){mob.getNavigation().stop();return;}
            boolean level=mob.getY()>=hull.minY-3&&mob.getY()<=hull.maxY+1.5;
            if((gap<=1.6&&level||mob.getBoundingBox().inflate(.6).intersects(hull))&&!mob.isPassenger()&&v.mount(mob,s.seat)){finish(s);return;}
            int assist=CrewConfig.ASSIST.get()*20;
            if(assist>0&&s.age>assist&&mob.position().distanceTo(near)<=CrewConfig.ASSIST_RANGE.get()&&!mob.isPassenger()&&v.mount(mob,s.seat)){
                HistoricalNationsArsenal.LOGGER.info("Crew {} climbed aboard {} after {} s without a walkable approach",mob.getUUID(),s.body,s.age/20);
                finish(s);return;
            }
            closeDoors(s,false);
            if(gap<s.best-.35){s.best=gap;s.stale=0;}else s.stale++;
            if(s.cooldown>0)s.cooldown--;
            if(s.targets.isEmpty()&&s.age%40==1||s.age%300==0)plan(s,l,v,hull,gap);
            BlockPos goal=s.index<s.targets.size()?s.targets.get(s.index):null;
            if(goal!=null&&s.stale>70){
                // This approach stalls: remember it and try the next side of the vehicle.
                s.failed.add(goal.asLong());s.index++;s.stale=0;s.cooldown=0;s.best=gap;
                if(s.index>=s.targets.size()){plan(s,l,v,hull,gap);s.direct=60;}
                goal=s.index<s.targets.size()?s.targets.get(s.index):null;
            }
            if(s.direct>0||goal==null||gap<4.5&&s.stale>15){
                if(s.direct>0)s.direct--;
                steer(near);
            }else if(s.cooldown==0&&(mob.getNavigation().isDone()||!goal.equals(mob.getNavigation().getTargetPos()))){
                Vec3 leg=leg(l,goal);
                mob.getNavigation().moveTo(leg.x,leg.y,leg.z,1.15);
                s.cooldown=20;
            }
            openDoors(s,l,near);
            mob.getLookControl().setLookAt(near.x,near.y+1,near.z);
        }
        private void finish(State s){closeDoors(s,true);ACTIVE.remove(mob.getUUID());mob.getNavigation().stop();}
        /** Long trips are split into reachable legs so the pathfinder's range limit never strands the NPC. */
        private Vec3 leg(ServerLevel l,BlockPos goal){
            Vec3 to=Vec3.atBottomCenterOf(goal);
            Vec3 d=to.subtract(mob.position());
            if(d.horizontalDistance()<=36)return to;
            Vec3 at=mob.position().add(d.multiply(1,0,1).normalize().scale(32));
            BlockPos column=BlockPos.containing(at);
            if(!l.hasChunkAt(column))return to;
            int y=l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,column.getX(),column.getZ());
            return new Vec3(column.getX()+.5,y,column.getZ()+.5);
        }
        private void steer(Vec3 near){
            mob.getNavigation().stop();
            mob.getMoveControl().setWantedPosition(near.x,Math.max(near.y,mob.getY()),near.z,1.0);
            if(mob.horizontalCollision&&(mob.onGround()||mob.isInWater()))mob.getJumpControl().jump();
        }
        private void plan(State s,ServerLevel l,Vehicle v,AABB hull,double gap){
            s.targets.clear();s.index=0;s.stale=0;s.best=gap;
            AABB inner=hull.inflate(.2,0,.2);
            int y0=Mth.floor(v.body().getY())-3,y1=Mth.floor(Math.min(hull.maxY,v.body().getY()+3));
            int x0=Mth.floor(hull.minX)-3,x1=Mth.floor(hull.maxX)+3,z0=Mth.floor(hull.minZ)-3,z1=Mth.floor(hull.maxZ)+3;
            record Spot(BlockPos pos,double score){}
            List<Spot> spots=new ArrayList<>();
            var p=new BlockPos.MutableBlockPos();
            for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){
                if(inner.contains(x+.5,inner.minY+.1,z+.5))continue;
                for(int y=y0;y<=y1;y++){
                    p.set(x,y,z);
                    int kind=footing(l,p);
                    if(kind==0||s.failed.contains(p.asLong()))continue;
                    Vec3 c=Vec3.atBottomCenterOf(p);
                    if(c.y<hull.minY-3||c.y>hull.maxY+1.5)continue;
                    spots.add(new Spot(p.immutable(),c.distanceTo(mob.position())+gap(hull,c)*1.5+(kind==2?8:0)));
                }
            }
            spots.sort(Comparator.comparingDouble(Spot::score));
            for(Spot spot:spots){
                if(s.targets.size()>=8)break;
                if(s.targets.stream().noneMatch(t->t.distSqr(spot.pos())<6.25))s.targets.add(spot.pos());
            }
            if(s.targets.isEmpty())s.failed.clear();
        }
        private boolean allowed(State s,ServerLevel l,BlockPos pos){
            if(s.actor==null)return false;
            return s.allowed.computeIfAbsent(pos.asLong(),k->Personnel.permits(l,pos,s.actor,false));
        }
        private void openDoors(State s,ServerLevel l,Vec3 near){
            Vec3 dir=mob.getDeltaMovement().multiply(1,0,1);
            var path=mob.getNavigation().getPath();
            if(path!=null&&!path.isDone())dir=Vec3.atBottomCenterOf(path.getNextNodePos()).subtract(mob.position());
            if(dir.lengthSqr()<1e-4)dir=near.subtract(mob.position());
            dir=dir.multiply(1,0,1);
            if(dir.lengthSqr()<1e-4)return;
            dir=dir.normalize();
            for(double ahead:new double[]{0,.9}){
                BlockPos base=BlockPos.containing(mob.getX()+dir.x*ahead,mob.getY()+.1,mob.getZ()+dir.z*ahead);
                for(BlockPos pos:new BlockPos[]{base,base.above()}){
                    BlockState st=l.getBlockState(pos);
                    if(st.getBlock() instanceof DoorBlock door&&door.type().canOpenByHand()&&!st.getValue(DoorBlock.OPEN)&&allowed(s,l,pos)){
                        door.setOpen(mob,l,st,pos,true);s.doors.add(pos.immutable());
                    }else if(st.getBlock() instanceof FenceGateBlock&&!st.getValue(FenceGateBlock.OPEN)&&allowed(s,l,pos)){
                        l.setBlock(pos,st.setValue(FenceGateBlock.OPEN,true),10);s.doors.add(pos.immutable());
                    }
                }
            }
        }
        /** Close what this NPC opened once it has passed through, so boarding never leaves a town's doors open. */
        private void closeDoors(State s,boolean all){
            if(s.doors.isEmpty()||!(mob.level() instanceof ServerLevel l))return;
            for(var it=s.doors.iterator();it.hasNext();){
                BlockPos pos=it.next();
                if(!all&&mob.position().distanceToSqr(Vec3.atCenterOf(pos))<6.25)continue;
                if(!l.getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class,new AABB(pos)).isEmpty())continue;
                BlockState st=l.getBlockState(pos);
                if(st.getBlock() instanceof DoorBlock door&&st.getValue(DoorBlock.OPEN))door.setOpen(mob,l,st,pos,false);
                else if(st.getBlock() instanceof FenceGateBlock&&st.getValue(FenceGateBlock.OPEN))l.setBlock(pos,st.setValue(FenceGateBlock.OPEN,false),10);
                it.remove();
            }
        }
    }
}
