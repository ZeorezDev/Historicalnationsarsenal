package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.registry.vehicle.AircraftKit;
import immersive_aircraft.entity.AirplaneEntity;
import net.minecraft.core.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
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
    static final DeferredRegister<SoundEvent> SOUNDS=DeferredRegister.create(ForgeRegistries.SOUND_EVENTS,ID);
    static {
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
        float gear,oldGear,remoteTurn,remotePitch,previousYaw,previousPitch;
        boolean remoteControls(){return isVehicle() && !isControlledByLocalInstance();}
        private static float control(float difference,float speed){
            return net.minecraft.util.Mth.clamp(net.minecraft.util.Mth.wrapDegrees(difference)/Math.max(.01f,speed),-1,1);
        }
        boolean running;
        public Airframe frame(){return Airframe.ALL.get(identifier.getPath());}
        @Override protected void defineSynchedData(){
            super.defineSynchedData();
            entityData.define(UP,false);
            entityData.define(READY,0L);
            entityData.define(AMMO,0);
        }
        @Override public void trigger(ServerPlayer pilot){AirCombat.fire(pilot,this);}
        public int reload(){return (int)Math.max(0,Math.min(200,entityData.get(READY)-level().getGameTime()));}
        void reload(int ticks){entityData.set(READY,level().getGameTime()+ticks);}
        void syncAmmo(){
            int count=0;
            for(int i=0;i<getContainerSize();i++) {
                var stack=getItem(i);
                if(!stack.isEmpty() && stack.is(HnaItems.all().get("de_rifle_ammo").get())) count+=stack.getCount();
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
            // Level-stance airframes need elevator authority during the takeoff roll.
            if (onGround() && isVehicle() && frame().pitch()==0 && getEnginePower()>.65f
                    && getDeltaMovement().horizontalDistance()>.30 && movementZ<-.25f)
                setXRot(net.minecraft.util.Mth.approach(getXRot(),-11f,1.5f));
            // IA keeps the forward momentum during a reversal. Assist pushback on the apron only.
            if (onGround() && isVehicle() && movementZ<-.25f && getEnginePower()<.03f && getEngineTarget()<.03f
                    && getDeltaMovement().horizontalDistance()<.20) {
                var heading=net.minecraft.world.phys.Vec3.directionFromRotation(0,getYRot());
                var motion=getDeltaMovement();
                double delta=Math.max(-.032,Math.min(0,-.12-motion.dot(heading)));
                setDeltaMovement(motion.add(heading.scale(delta)));
            }
        }
        @Override public void tick() {
            super.tick();
            if (isRemoved()) return;
            // IA sends position and heading. Reconstruct control deflections on non-piloting peers.
            if (remoteControls() && tickCount>1) {
                var stats=getProperties();
                remoteTurn+=.4f*(control(previousYaw-getYRot(),stats.get(immersive_aircraft.item.upgrade.VehicleStat.YAW_SPEED))-remoteTurn);
                remotePitch+=.4f*(control(getXRot()-previousPitch,stats.get(immersive_aircraft.item.upgrade.VehicleStat.PITCH_SPEED))-remotePitch);
                if(!onGround()) setZRot(-remoteTurn*stats.get(immersive_aircraft.item.upgrade.VehicleStat.ROLL_FACTOR));
            } else {remoteTurn=remotePitch=0;}
            previousYaw=getYRot();
            previousPitch=getXRot();
            if (level().isClientSide) {
                oldGear=gear;
                gear=net.minecraft.util.Mth.approach(gear,entityData.get(UP)?1:0,.035f);
            } else {
                if (isVehicle() && frame().armed() && tickCount%10==0) syncAmmo();
                if (!frame().fixed() && tickCount%5==0) entityData.set(UP,!onGround() && getEnginePower()>.18 &&
                        level().noCollision(this,getBoundingBox().expandTowards(0,-6,0)));
                if (running && getEnginePower()<.025) {
                    playSound(SoundEvents.FIRE_EXTINGUISH,.38f,.65f);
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
        if (!ready(world,c,p,f)) {
            p.displayClientMessage(f.id().equals(MODEL)?Component.translatable("hna.flight.hangar"):
                    Component.translatable("hna.flight.space",2*f.halfWidth()+1,2*f.halfDepth()+1,f.roof()),true);
            return InteractionResult.FAIL;
        }
        var plane=PLANES.get(f.id()).get().create(world);
        if (plane==null) return InteractionResult.FAIL;
        plane.moveTo(c.getX()+.5,c.getY()+1.02,c.getZ()+(f.id().equals(MODEL)?2.5:.5+f.length()/2-f.nose()),0,-f.pitch());
        if (!world.addFreshEntity(plane)) return InteractionResult.FAIL;
        VehicleOwnership.get(world.getServer()).registerPlaced(plane.getUUID(),p.getUUID(),f.id(),world.getGameTime());
        if (!p.getAbilities().instabuild) ctx.getItemInHand().shrink(1);
        return InteractionResult.CONSUME;
    }
}
