package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.registry.vehicle.AircraftKit;
import immersive_aircraft.entity.AirplaneEntity;
import net.minecraft.core.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.*;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleCommands;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.ChatFormatting;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.*;
import net.minecraft.network.syncher.*;
import net.minecraft.nbt.CompoundTag;
import dev.zeorez.historicalnationsarsenal.registry.entity.ArmourRound;

@Mod(Aviation.ID)
public final class Aviation {
    public static final String ID="hna_aviation";
    private static final String MODEL="de_fi156";
    private static final DeferredRegister<EntityType<?>> TYPES=DeferredRegister.create(ForgeRegistries.ENTITY_TYPES,ID);
    static final Map<String,RegistryObject<EntityType<Storch>>> PLANES=new LinkedHashMap<>();
    static final Map<String,RegistryObject<SoundEvent>> ENGINES=new HashMap<>();
    static final Map<String,RegistryObject<SoundEvent>> AUX_SOUNDS=new HashMap<>();
    static final DeferredRegister<SoundEvent> SOUNDS=DeferredRegister.create(ForgeRegistries.SOUND_EVENTS,ID);
    static {
        for(String aux:List.of("engine_start_piston","engine_stop_piston","engine_start_jet","engine_stop_jet",
                "gear_move","cockpit_control","flight_wind","touchdown","water_splash",
                "air_mg_su","air_cannon_su","air_heavy_su")) {
            AUX_SOUNDS.put(aux,SOUNDS.register(aux,()->SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(ID,aux))));
        }
        Airframe.ALL.forEach((id,f)->{
            PLANES.put(id,TYPES.register(id,()->EntityType.Builder.<Storch>of(Storch::new,MobCategory.MISC)
                    .sized(f.body(),id.equals(MODEL)?2.75f:f.y()+f.body()*.4f)
                    .clientTrackingRange(12).updateInterval(2).build(id)));
            ENGINES.put(id,SOUNDS.register(id,()->SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(ID,id))));
        });
    }
    public static final RegistryObject<EntityType<Storch>> PLANE=PLANES.get(MODEL);

    public Aviation() {
        dev.zeorez.historicalnationsarsenal.crew.Vehicle.Adapters.aviation=e->e instanceof Storch p?new AirCrew(p):null;
        TYPES.register(FMLJavaModLoadingContext.get().getModEventBus());
        SOUNDS.register(FMLJavaModLoadingContext.get().getModEventBus());
        ArmourRound.aviation=new AirCombat();
        AircraftKit.assemble=Aviation::assemble;
        VehicleCommands.aircraftRiding=p->p.getVehicle() instanceof Storch plane
                && VehicleOwnership.get(p.server).entry(plane.getUUID()).isPresent()
                ? Optional.of(new VehicleCommands.Riding(plane.getUUID(),plane.frame().id(),plane.getControllingPassenger()==p))
                : Optional.empty();
    }

    /** Same HNC ownership rules as the MTS vehicles: owners, named drivers, offices and war seizure decide who flies. */
    static boolean mayFly(ServerPlayer p,Storch plane) {
        if (!HnaConfig.VEHICLE_PROTECTION.get() || HnaConfig.VEHICLE_OPERATOR_BYPASS.get() && p.hasPermissions(3)) return true;
        var entry=VehicleOwnership.get(p.server).entry(plane.getUUID());
        return entry.isEmpty() || VehicleOwnership.canUse(p.server,entry.get(),p.getUUID());
    }
    static void deny(ServerPlayer p,Storch plane) {
        VehicleOwnership.get(p.server).entry(plane.getUUID()).ifPresent(e->p.displayClientMessage(Component.translatable(
                "hna.vehicle.denied",VehicleOwnership.ownerName(p.server,e)).withStyle(ChatFormatting.RED),true));
    }

    public static final class Storch extends AirplaneEntity implements ArmourRound.Armed {
        static final EntityDataAccessor<Boolean> UP=SynchedEntityData.defineId(Storch.class,EntityDataSerializers.BOOLEAN);
        static final EntityDataAccessor<Long> READY=SynchedEntityData.defineId(Storch.class,EntityDataSerializers.LONG);
        static final EntityDataAccessor<Integer> AMMO=SynchedEntityData.defineId(Storch.class,EntityDataSerializers.INT);
        static final EntityDataAccessor<Integer> SHOT_SEQ=SynchedEntityData.defineId(Storch.class,EntityDataSerializers.INT);
        float gear,oldGear,remoteTurn,remotePitch,previousYaw,previousPitch,wheelSpin,oldWheelSpin;
        int muzzleIndex;
        boolean running,wasSurface=true,lastGearUp;
        boolean remoteControls(){return isVehicle() && !isControlledByLocalInstance();}
        private static float control(float difference,float speed){
            return Mth.clamp(Mth.wrapDegrees(difference)/Math.max(.01f,speed),-1,1);
        }
        public Airframe frame(){return Airframe.ALL.get(identifier.getPath());}
        @Override protected void defineSynchedData(){
            super.defineSynchedData();
            entityData.define(UP,false);
            entityData.define(READY,0L);
            entityData.define(AMMO,0);
            entityData.define(SHOT_SEQ,0);
        }
        void notifyShot(){entityData.set(SHOT_SEQ,entityData.get(SHOT_SEQ)+1);}
        @Override public void trigger(ServerPlayer pilot){AirCombat.fire(pilot,this);}
        public int reload(){return (int)Math.max(0,Math.min(200,entityData.get(READY)-level().getGameTime()));}
        void reload(int ticks){entityData.set(READY,level().getGameTime()+ticks);}
        void syncAmmo(){
            int count=0;
            var f=frame();
            for(int i=0;i<getContainerSize();i++) {
                var stack=getItem(i);
                if(f.validAmmo(stack)) count+=stack.getCount();
            }
            entityData.set(AMMO,count);
        }
        @Override public void openInventory(ServerPlayer player) {
            if(mayFly(player,this)) super.openInventory(player);
            else deny(player,this);
        }
        @Override protected void addAdditionalSaveData(CompoundTag tag){
            super.addAdditionalSaveData(tag);
            tag.putInt("HnaReload",reload());
        }
        @Override protected void readAdditionalSaveData(CompoundTag tag){
            super.readAdditionalSaveData(tag);
            reload(tag.getInt("HnaReload"));
        }
        @Override protected SoundEvent getEngineSound(){return ENGINES.get(frame().id()).get();}
        @Override protected SoundEvent getEngineStartSound(){
            var ev=AUX_SOUNDS.get(frame().jet()?"engine_start_jet":"engine_start_piston");
            return ev!=null?ev.get():super.getEngineStartSound();
        }
        @Override protected float getEngineVolume(){
            var f=frame();
            return Math.min(.75f,.22f+.18f*getEnginePower()+Math.min(.14f,f.engineCount()*.035f));
        }
        @Override protected float getEnginePitch(){
            float spd=(float)Math.min(1.2,getDeltaMovement().length());
            return frame().jet()?.82f+.36f*getEnginePower()+.12f*spd:.78f+.34f*getEnginePower()+.14f*spd;
        }
        @Override protected float getEngineReactionSpeed(){
            var f=frame();
            return f.jet()?27f:18f+Math.min(10f,f.span()*.18f);
        }
        @Override public boolean worksUnderWater(){
            return frame().seaplane() && !isEyeInFluid(FluidTags.WATER);
        }
        // The hull drag below already covers the water run. IA's swimming friction on top would hold a boat under planing speed.
        @Override protected float getWaterDecay(){
            return frame().seaplane() && !isEyeInFluid(FluidTags.WATER)?.985f:super.getWaterDecay();
        }
        @Override public boolean canTurnOnEngine(Entity pilot){
            return pilot instanceof Player || pilot instanceof Mob;
        }
        public double waterSurfaceY(){
            BlockPos base=BlockPos.containing(getX(),getY(),getZ());
            for(int dy=2;dy>=-2;dy--){
                BlockPos check=base.above(dy);
                var fluid=level().getFluidState(check);
                if(fluid.is(FluidTags.WATER) && level().getFluidState(check.above()).isEmpty())
                    return check.getY()+fluid.getHeight(level(),check);
            }
            return Double.NaN;
        }
        public boolean seaplaneOnWater(){
            if(!frame().seaplane() || isEyeInFluid(FluidTags.WATER)) return false;
            if(isInWater() || inWaterLevel>.04f) return true;
            double wy=waterSurfaceY();
            return !Double.isNaN(wy) && getY()<=wy+.22 && getY()>=wy-1.2;
        }
        public boolean parkedSurface(){
            return onGround() || seaplaneOnWater();
        }
        @Override public boolean hurt(net.minecraft.world.damagesource.DamageSource src,float damage){
            if(src.getEntity() instanceof ServerPlayer p && !AirCombat.enemy(p,this)) return false;
            return super.hurt(src,damage);
        }
        public Storch(EntityType<? extends Storch> type, Level level) { super(type,level,true); }
        @Override public Item asItem() { return HnaItems.all().get(frame().id()).get(); }
        @Override public double getZoom() { return Math.max(10,frame().span()*.82); }

        @Override public LivingEntity getControllingPassenger() {
            return getFirstPassenger() instanceof LivingEntity le ? le : null;
        }
        /** Set while a ticket holder boards, so that they take a cabin seat even if they could fly the aircraft. */
        boolean ticketed;
        // Vanilla puts a boarding player in front of any mob, which would hand the controls of an NPC-flown aircraft to its passenger.
        @Override protected void addPassenger(Entity rider) {
            var crew=getPassengers();
            super.addPassenger(rider);
            if (rider instanceof ServerPlayer sp && !crew.isEmpty() && getFirstPassenger()==rider && (ticketed || !mayFly(sp,this))) {
                var order=com.google.common.collect.ImmutableList.<Entity>builder().addAll(crew).add(rider).build();
                net.minecraftforge.fml.util.ObfuscationReflectionHelper.setPrivateValue(Entity.class,this,order,"f_19823_");
            }
        }
        // Immersive Aircraft: a sneak-click opens the hold or ejects the pilot, and the first passenger is the pilot.
        @Override public InteractionResult interact(Player player,InteractionHand hand) {
            if (player instanceof ServerPlayer sp) {
                boolean passenger=player.getItemInHand(hand).isEmpty() && getPassengers().size()<frame().seats()
                        && !player.isShiftKeyDown() && getControllingPassenger()!=null;
                if (!mayFly(sp,this)) {
                    if (!passenger || !HnaConfig.VEHICLE_OPEN_PASSENGER_SEATS.get()) {
                        deny(sp,this);
                        return InteractionResult.FAIL;
                    }
                }
                if (passenger && dev.zeorez.historicalnationsarsenal.crew.Fares.offer(getUUID(),sp))
                    return InteractionResult.CONSUME;
            }
            return super.interact(player,hand);
        }

        // Backstop for seat order changes: when the pilot leaves, IA moves the passenger into the pilot's seat.
        @Override protected void updateController() {
            super.updateController();
            var f=frame();
            boolean onWater=seaplaneOnWater();
            // Level-stance airframes and planing seaplanes need elevator authority during the takeoff run.
            if ((onGround() || onWater) && isVehicle() && (f.pitch()==0 || onWater) && getEnginePower()>.58f
                    && getDeltaMovement().horizontalDistance()>(onWater?.24:.30) && movementZ<-.22f)
                setXRot(Mth.approach(getXRot(),-11.5f,1.5f));
            // IA keeps the forward momentum during a reversal. Assist pushback / idle water taxi on the apron or dock.
            if ((onGround() || onWater) && isVehicle() && Math.abs(movementZ)>.22f && getEnginePower()<.04f && getEngineTarget()<.04f
                    && getDeltaMovement().horizontalDistance()<.22) {
                var heading=Vec3.directionFromRotation(0,getYRot());
                var motion=getDeltaMovement();
                double target=movementZ>0?.12:-.12;
                double delta=Mth.clamp(target-motion.dot(heading),-.032,.032);
                setDeltaMovement(motion.add(heading.scale(delta)));
            }
        }
        @Override public void tick() {
            super.tick();
            if (isRemoved()) return;
            var f=frame();
            boolean onWater=seaplaneOnWater();
            if (onWater) {
                fallDistance=0;
                double wy=waterSurfaceY();
                // Only the side that simulates the plane may move it: a server push would reset the pilot client's speed.
                if (!Double.isNaN(wy) && isControlledByLocalInstance()) {
                    var m=getDeltaMovement();
                    double horiz=m.horizontalDistance();
                    double targetY=wy-.30+Math.min(.22,horiz*.38);
                    double lift=(getEnginePower()>.58f && horiz>.24 && getXRot()<-4f)?.026*Math.min(1.2,horiz*2.4):0;
                    double ny=m.y*.70+Mth.clamp((targetY-getY())*.18,-.045,.095)+lift;
                    double drag=horiz>.26?.985:.94;
                    setDeltaMovement(m.x*drag,ny,m.z*drag);
                    setZRot(getRoll()*.84f);
                    if (horiz<.22 && (!isVehicle() || Math.abs(movementZ)<.2f))
                        setXRot(Mth.approach(getXRot(),-2.5f,.8f));
                }
            } else if (f.seaplane() && !f.amphibian() && onGround() && isControlledByLocalInstance()) {
                // Pure flying-boat hulls skid to a short stop on dry land rather than rolling freely on invisible wheels.
                var m=getDeltaMovement();
                setDeltaMovement(m.x*.82,m.y,m.z*.82);
            }
            // IA sends position and heading. Reconstruct control deflections on non-piloting peers.
            if (remoteControls() && tickCount>1) {
                var stats=getProperties();
                remoteTurn+=.4f*(control(previousYaw-getYRot(),stats.get(immersive_aircraft.item.upgrade.VehicleStat.YAW_SPEED))-remoteTurn);
                remotePitch+=.4f*(control(getXRot()-previousPitch,stats.get(immersive_aircraft.item.upgrade.VehicleStat.PITCH_SPEED))-remotePitch);
                if(!onGround() && !onWater) setZRot(-remoteTurn*stats.get(immersive_aircraft.item.upgrade.VehicleStat.ROLL_FACTOR));
            } else {remoteTurn=remotePitch=0;}
            previousYaw=getYRot();
            previousPitch=getXRot();
            boolean surface=onGround() || onWater;
            if (level().isClientSide) {
                oldGear=gear;
                gear=Mth.approach(gear,entityData.get(UP)?1:0,.035f);
                oldWheelSpin=wheelSpin;
                if (onGround()) wheelSpin=(wheelSpin+(float)(getDeltaMovement().horizontalDistance()*140f))%360f;
            } else {
                if (isVehicle() && f.armed() && tickCount%10==0) syncAmmo();
                if (f.retractable() && tickCount%5==0) {
                    boolean up=!surface && (getEnginePower()>.18 || onWater) &&
                            level().noCollision(this,getBoundingBox().expandTowards(0,-5,0));
                    if (f.amphibian() && onWater) up=true;
                    if (up!=lastGearUp) {
                        lastGearUp=up;
                        var gs=AUX_SOUNDS.get("gear_move");
                        if (gs!=null) playSound(gs.get(),.65f,up?1.04f:.92f);
                    }
                    entityData.set(UP,up);
                }
                if (!wasSurface && surface && tickCount>15) {
                    var ls=AUX_SOUNDS.get(onWater?"water_splash":"touchdown");
                    if (ls!=null) playSound(ls.get(),.75f,.95f+random.nextFloat()*.1f);
                }
                wasSurface=surface;
                if (running && getEnginePower()<.025) {
                    var stop=AUX_SOUNDS.get(f.jet()?"engine_stop_jet":"engine_stop_piston");
                    playSound(stop!=null?stop.get():SoundEvents.FIRE_EXTINGUISH,.52f,f.jet()?.92f:.85f);
                    running=false;
                }
                if(getEnginePower()>.18) running=true;
            }
            if (!level().isClientSide && tickCount%10==0 && getControllingPassenger() instanceof ServerPlayer sp && !mayFly(sp,this)) {
                sp.stopRiding();
                deny(sp,this);
            }
        }

        @Override public void remove(RemovalReason reason) {
            if (reason.shouldDestroy() && level() instanceof ServerLevel world)
                VehicleOwnership.get(world.getServer()).remove(getUUID());
            super.remove(reason);
        }
    }

    // The apron is north/south. Main wheels sit two blocks south of the floor centre.
    static boolean ready(ServerLevel world,BlockPos c,ServerPlayer user) {
        return ready(world,c,user,Airframe.ALL.get(MODEL));
    }
    static boolean ready(ServerLevel world,BlockPos c,ServerPlayer user,Airframe f) {
        int w=f.halfWidth(),d=f.halfDepth(),h=f.roof();
        if (!world.hasChunksAt(c.offset(-w,0,-d),c.offset(w,h,d)) || !world.getBlockState(c).is(Blocks.IRON_BLOCK)) return false;
        for (int x=-w;x<=w;x++) for (int z=-d;z<=d;z++) {
            var p=c.offset(x,0,z);
            if (!world.getWorldBorder().isWithinBounds(p) || !world.getBlockState(p).isFaceSturdy(world,p,Direction.UP)
                    || !world.getBlockState(p.above(h)).isFaceSturdy(world,p.above(h),Direction.DOWN)) return false;
            if (!world.mayInteract(user,p) || !HncBridge.canAssemble(world,p,user.getUUID())) return false;
            for (int y=1;y<h;y++) {
                var block=world.getBlockState(p.above(y));
                if (Math.abs(x)==w) {
                    if (Math.abs(z)==d && !block.is(Blocks.IRON_BLOCK)) return false;
                } else if (!block.isAir()) return false;
            }
        }
        return world.getEntities(user,new AABB(c.offset(1-w,1,-d),c.offset(w,h,d+1)),e->!e.isSpectator() && e.isPickable()).isEmpty();
    }

    /** Player-built seaplane dock: an authorized quay iron block opening onto a clear, deep water slipway. */
    static Direction readySeaplaneDock(ServerLevel world,BlockPos quay,ServerPlayer user,Airframe f) {
        if (!f.seaplane() || !world.getBlockState(quay).is(Blocks.IRON_BLOCK)
                || !world.mayInteract(user,quay) || !HncBridge.canAssemble(world,quay,user.getUUID())) return null;
        int w=f.halfWidth(),d=f.halfDepth(),h=f.roof();
        for (var dir:List.of(Direction.SOUTH,Direction.NORTH,Direction.EAST,Direction.WEST)) {
            BlockPos center=quay.relative(dir,d+2);
            if (!world.hasChunksAt(center.offset(-Math.max(w,d),-2,-Math.max(w,d)),center.offset(Math.max(w,d),h,Math.max(w,d)))) continue;
            boolean ok=true;
            for (int along=-d;along<=d && ok;along++) for (int across=-w;across<=w && ok;across++) {
                BlockPos col=quay.relative(dir,d+2+along).relative(dir.getClockWise(),across);
                if (!world.getWorldBorder().isWithinBounds(col) || !world.mayInteract(user,col)
                        || !HncBridge.canAssemble(world,col,user.getUUID())) { ok=false; break; }
                if (!world.getFluidState(col).is(FluidTags.WATER) || !world.getFluidState(col.below()).is(FluidTags.WATER)) { ok=false; break; }
                for (int y=1;y<=h;y++) if (!world.getBlockState(col.above(y)).isAir()) { ok=false; break; }
            }
            if (!ok) continue;
            BlockPos a=quay.relative(dir,2).relative(dir.getCounterClockWise(),w);
            BlockPos b=quay.relative(dir,2*d+2).relative(dir.getClockWise(),w).above(h);
            var box=new AABB(Math.min(a.getX(),b.getX()),quay.getY()-1,Math.min(a.getZ(),b.getZ()),
                    Math.max(a.getX(),b.getX())+1,quay.getY()+h+1,Math.max(a.getZ(),b.getZ())+1);
            if (world.getEntities(user,box,e->!e.isSpectator() && e.isPickable()).isEmpty()) return dir;
        }
        return null;
    }

    static InteractionResult assemble(UseOnContext ctx) {
        if (ctx.getClickedFace()!=Direction.UP || !(ctx.getItemInHand().getItem() instanceof AircraftKit kit)) return InteractionResult.PASS;
        if (ctx.getLevel().isClientSide) return InteractionResult.SUCCESS;
        if (!(ctx.getPlayer() instanceof ServerPlayer p) || !p.mayBuild() || p.isSpectator()) return InteractionResult.FAIL;
        var world=p.serverLevel();
        var c=ctx.getClickedPos();
        var f=Airframe.ALL.get(kit.definition().id());
        if(f==null) return InteractionResult.FAIL;
        if(HnaConfig.ENFORCE_AVAILABILITY.get() && HncBridge.historicalDate(p.server)
                .filter(date->!kit.definition().availability().availableOn(date)).isPresent()) {
            p.displayClientMessage(Component.translatable("hna.flight.locked"),true);
            return InteractionResult.FAIL;
        }
        boolean landHangar=ready(world,c,p,f);
        Direction waterDir=landHangar?null:readySeaplaneDock(world,c,p,f);
        if (!landHangar && waterDir==null) {
            p.displayClientMessage(f.id().equals(MODEL)?Component.translatable("hna.flight.hangar"):
                    Component.translatable(f.seaplane()?"hna.flight.seaplane_space":"hna.flight.space",
                            2*f.halfWidth()+1,2*f.halfDepth()+1,f.roof()),true);
            return InteractionResult.FAIL;
        }
        var plane=PLANES.get(f.id()).get().create(world);
        if (plane==null) return InteractionResult.FAIL;
        if (waterDir!=null) {
            BlockPos slip=c.relative(waterDir,f.halfDepth()+2);
            double wy=slip.getY()+world.getFluidState(slip).getHeight(world,slip);
            plane.moveTo(slip.getX()+.5,wy-.26,slip.getZ()+.5,waterDir.toYRot(),-2.5f);
        } else {
            plane.moveTo(c.getX()+.5,c.getY()+1.02,c.getZ()+(f.id().equals(MODEL)?2.5:.5+f.length()/2-f.nose()),0,-f.pitch());
        }
        if (!world.addFreshEntity(plane)) return InteractionResult.FAIL;
        VehicleOwnership.get(world.getServer()).registerPlaced(plane.getUUID(),p.getUUID(),f.id(),world.getGameTime());
        if (!p.getAbilities().instabuild) ctx.getItemInHand().shrink(1);
        return InteractionResult.CONSUME;
    }
}
