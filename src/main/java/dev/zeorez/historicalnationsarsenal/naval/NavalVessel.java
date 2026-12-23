package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * A vessel of the HNA naval engine. The server simulates thrust, rudder, buoyancy, collisions, fuel and damage; clients
 * interpolate the synced pose and carry the local player. There is one entity per vessel: decks, rooms, seats and
 * stations are data in its {@link HullSpec}, never separate entities.
 */
public class NavalVessel extends Entity {
    public static final String[] TELEGRAPH = {"full_astern", "half_astern", "stop", "slow", "half", "full", "flank"};
    public static final int MIN_TELEGRAPH = -2, MAX_TELEGRAPH = 4;
    /** Displayed speed: fictional gameplay knots per block per second, chosen so a destroyer at full ahead reads about 30. */
    public static final double KNOTS_PER_BPS = 4.0;

    private static final EntityDataAccessor<String> SPEC = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Float> YAW = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> SPEED = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> YAW_RATE = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> RUDDER = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> USED_SLOTS = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> ORDER = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> FUEL = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> HEALTH = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Byte> FLAGS = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Float> DEPTH = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> DEPTH_ORDER = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> OXYGEN = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<CompoundTag> SEATS = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.COMPOUND_TAG);
    /** Gun laying and recoil: b<i> bearing, e<i> elevation (degrees), f<i> game time of the last salvo. */
    private static final EntityDataAccessor<CompoundTag> GUNS = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.COMPOUND_TAG);
    public static final int ANCHORED = 1, DOCKED = 2, SINKING = 4, AGROUND = 8;

    /** Client hooks: engine sound, local-player carrying and effects. Set by the client setup; no-ops on a server. */
    public interface ClientHooks {
        void tick(NavalVessel v, VesselPose before, VesselPose after);
        void removed(NavalVessel v);
    }
    public static ClientHooks client = null;

    private HullSpec spec;
    private VesselPose pose, prevPose;
    /** Water surface under the hull while it last floated: where a foundering hull releases its cargo. */
    private double lastSurface = Double.NaN;
    private double vy;
    private int rudderInput, sinkTicks, lastInput;
    private float clientYaw, prevClientYaw;
    private int lerpSteps;
    private double lerpX, lerpY, lerpZ;
    private final Map<UUID, Integer> seats = new HashMap<>();
    private SimpleContainer cargo = new SimpleContainer(0);
    /** Animation state for renderers: propeller angle (radians), anchor drop fraction. */
    public float propAngle, prevPropAngle, anchorDrop, prevAnchorDrop;
    public int lastShot;
    // gun mounts: server targets and current laying; the client keeps the previous laying for smooth rendering
    private float[] gunBearing = new float[0], gunElev = new float[0], gunTargetB = new float[0], gunTargetE = new float[0];
    private float[] prevGunBearing = new float[0], prevGunElev = new float[0];
    private long[] gunFired = new long[0];
    private boolean gunsDirty;
    private int traverseSoundAt;
    private float recoilRoll, prevRecoilRoll, recoilRollVel, recoilPitch, prevRecoilPitch, recoilPitchVel;

    public NavalVessel(EntityType<? extends NavalVessel> type, Level level) {
        super(type, level);
        noPhysics = true;
        blocksBuilding = true;
    }

    @Override protected void defineSynchedData() {
        entityData.define(NET,0f);
        entityData.define(SPEC, "");
        entityData.define(YAW, 0f);
        entityData.define(SPEED, 0f);
        entityData.define(YAW_RATE, 0f);
        entityData.define(RUDDER, 0f);
        entityData.define(USED_SLOTS, 0);
        entityData.define(ORDER, 0);
        entityData.define(FUEL, 0f);
        entityData.define(HEALTH, 1f);
        entityData.define(FLAGS, (byte) 0);
        entityData.define(DEPTH, 0f);
        entityData.define(DEPTH_ORDER, 0f);
        entityData.define(OXYGEN, 1f);
        entityData.define(SEATS, new CompoundTag());
        entityData.define(GUNS, new CompoundTag());
    }

    private void syncSeats() {
        CompoundTag t = new CompoundTag();
        seats.forEach((u, i) -> t.putInt(u.toString(), i));
        entityData.set(SEATS, t);
    }

    // ---------------------------------------------------------------- state

    public HullSpec spec() { return spec; }
    public String specId() { return entityData.get(SPEC); }
    public float yawDegrees() { return level().isClientSide ? clientYaw : entityData.get(YAW); }
    public float yawDegrees(float partial) { return level().isClientSide ? Mth.rotLerp(partial, prevClientYaw, clientYaw) : entityData.get(YAW); }
    public double speed() { return entityData.get(SPEED); }
    public float yawRate() { return entityData.get(YAW_RATE); }
    public float rudder() { return entityData.get(RUDDER); }
    public int usedSlots() { return entityData.get(USED_SLOTS); }
    public int order() { return entityData.get(ORDER); }
    public float fuel() { return entityData.get(FUEL); }
    public float health() { return entityData.get(HEALTH); }
    public float depth() { return entityData.get(DEPTH); }
    public float depthOrder() { return entityData.get(DEPTH_ORDER); }
    public float oxygen() { return entityData.get(OXYGEN); }
    public boolean flag(int f) { return (entityData.get(FLAGS) & f) != 0; }
    private void setFlag(int f, boolean on) {
        byte b = entityData.get(FLAGS);
        entityData.set(FLAGS, (byte) (on ? b | f : b & ~f));
    }
    public SimpleContainer cargo() { return cargo; }
    public VesselPose pose() { return pose != null ? pose : computePose(1); }

    /** An admin or test teleport: forget the cached pose so stations and decks follow at once (nothing aboard is dragged). */
    @Override public void teleportTo(double x, double y, double z) {
        super.teleportTo(x, y, z);
        if (isAddedToWorld()) DeckPhysics.update(this);
        pose = null;
        prevPose = null;
    }
    public double maxSpeed() { return spec == null ? 0 : spec.maxSpeed() * NavalConfig.server(NavalConfig.SPEED_MULTIPLIER, 1); }

    public void setup(HullSpec s, float yawDeg) {
        entityData.set(SPEC, s.id());
        entityData.set(YAW, yawDeg);
        entityData.set(FUEL, (float) (s.fuelCapacity() * .5));
        entityData.set(HEALTH, (float) s.health());
        entityData.set(OXYGEN, 1f);
        applySpec();
        clientYaw = prevClientYaw = yawDeg;
        setYRot(yawDeg);
        setBoundingBox(makeBoundingBox());
    }

    private void applySpec() {
        HullSpec s = HullSpec.get(entityData.get(SPEC));
        if (s == spec) return;
        spec = s;
        int g = s == null ? 0 : s.guns().size();
        gunBearing = new float[g]; gunElev = new float[g]; gunTargetB = new float[g]; gunTargetE = new float[g];
        prevGunBearing = new float[g]; prevGunElev = new float[g]; gunFired = new long[g];
        for (int i = 0; i < g; i++) {
            float stow = s.guns().get(i).stow();
            gunBearing[i] = gunTargetB[i] = prevGunBearing[i] = stow;
        }
        if (s != null && cargo.getContainerSize() != s.cargoRows() * 9) {
            SimpleContainer old = cargo;
            cargo = new SimpleContainer(s.cargoRows() * 9) {
                @Override public void setChanged() {
                    super.setChanged();
                    if (level().isClientSide) return;
                    int used=0;
                    for(int i=0;i<getContainerSize();i++) if(!getItem(i).isEmpty()) used++;
                    entityData.set(USED_SLOTS,used);
                }
                @Override public boolean stillValid(Player p) { return isAlive() && p instanceof ServerPlayer sp && mayCommand(sp) && stationNear(p, "cargo", 8); }
            };
            for (int i = 0; i < Math.min(old.getContainerSize(), cargo.getContainerSize()); i++) cargo.setItem(i, old.getItem(i));
        }
    }

    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (SPEC.equals(key)) { applySpec(); setBoundingBox(makeBoundingBox()); }
        if (GUNS.equals(key) && level().isClientSide && spec != null) {
            CompoundTag t = entityData.get(GUNS);
            for (int i = 0; i < gunBearing.length; i++) {
                if (t.contains("b" + i)) gunTargetB[i] = t.getFloat("b" + i);
                if (t.contains("e" + i)) gunTargetE[i] = t.getFloat("e" + i);
                gunFired[i] = t.getLong("f" + i);
            }
        }
        if (SEATS.equals(key) && level().isClientSide) {
            seats.clear();
            CompoundTag t = entityData.get(SEATS);
            for (String k : t.getAllKeys()) seats.put(UUID.fromString(k), t.getInt(k));
        }
        if (YAW.equals(key) && level().isClientSide && pose == null) clientYaw = prevClientYaw = entityData.get(YAW);
    }

    @Override protected AABB makeBoundingBox() {
        if (spec == null) return super.makeBoundingBox();
        double yaw = Math.toRadians(yawDegrees());
        double c = Math.abs(Math.cos(yaw)), s = Math.abs(Math.sin(yaw));
        double ex = c * spec.beam() / 2 + s * spec.length() / 2, ez = s * spec.beam() / 2 + c * spec.length() / 2;
        return new AABB(getX() - ex, getY() - spec.draft(), getZ() - ez, getX() + ex, getY() + spec.height(), getZ() + ez);
    }

    /** Heel from turning under way, radians (positive rolls to port's side up, as in {@link VesselPose}). */
    public double heel() {
        if (spec == null) return 0;
        double frac = speed() / Math.max(1e-4, maxSpeed());
        return Mth.clamp(yawRate() * frac * Math.toRadians(2.5), -Math.toRadians(5), Math.toRadians(5));
    }

    /** The current pose including wave rocking and heel, a pure function of synced state so both sides agree. */
    public VesselPose computePose(float partial) {
        double yaw = Math.toRadians(yawDegrees(partial));
        double x = Mth.lerp(partial, xo, getX()), y = Mth.lerp(partial, yo, getY()), z = Mth.lerp(partial, zo, getZ());
        if (spec == null) return new VesselPose(x, y, z, yaw, 0, 0);
        double t = level().getGameTime() + partial;
        double size = Math.max(6, spec.length());
        double phase = (getUUID().getLeastSignificantBits() & 1023) / 163.0;
        double amp = Math.toRadians(2.0 / Math.sqrt(size / 6));
        double underwater = spec.submarine() ? Mth.clamp(depth() / 3.0, 0, 1) : 0;
        double sea = (1 - underwater) * (flag(AGROUND) ? 0 : 1);
        double max = Math.max(1e-4, maxSpeed());
        double frac = speed() / max;
        double heel = heel();
        double hydroPitch = spec.submarine() ? Math.toRadians(Mth.clamp((depth() - depthOrder()) * 2.8, -10.5, 10.5)) : 0;
        double roll = sea * amp * Math.sin(t * .052 + phase) + heel + Mth.lerp(partial, prevRecoilRoll, recoilRoll);
        double pitch = sea * amp * .55 * Math.sin(t * .037 + phase * 1.7) + Math.toRadians(Mth.clamp(frac, -1, 1) * 9 / Math.sqrt(size))
                + Mth.lerp(partial, prevRecoilPitch, recoilPitch) + hydroPitch;
        if (flag(SINKING)) { roll += Math.toRadians(sinkTicks * .04); pitch -= Math.toRadians(sinkTicks * .03); }
        return new VesselPose(x, y, z, yaw, pitch, roll);
    }

    // ---------------------------------------------------------------- tick

    @Override public void tick() {
        super.tick();
        netPrevious=netRender;
        netRender=Mth.approach(netRender,net(),.025f);
        applySpec();
        if (spec == null) {
            if (!level().isClientSide && tickCount > 40) {
                dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER.warn("[naval] removing vessel {} with unknown hull '{}' at {}", getUUID(), entityData.get(SPEC), position());
                discard();
            }
            return;
        }
        VesselPose before = pose != null ? pose : computePose(1);
        prevPropAngle = propAngle;
        prevAnchorDrop = anchorDrop;
        prevRecoilRoll = recoilRoll;
        prevRecoilPitch = recoilPitch;
        recoilRollVel = (recoilRollVel - recoilRoll * 0.14f) * 0.80f;
        recoilRoll += recoilRollVel;
        if (Math.abs(recoilRoll) < 1e-5f && Math.abs(recoilRollVel) < 1e-5f) recoilRoll = recoilRollVel = 0;
        recoilPitchVel = (recoilPitchVel - recoilPitch * 0.16f) * 0.78f;
        recoilPitch += recoilPitchVel;
        if (Math.abs(recoilPitch) < 1e-5f && Math.abs(recoilPitchVel) < 1e-5f) recoilPitch = recoilPitchVel = 0;
        if (level().isClientSide) clientTick(); else serverTick();
        pose = computePose(1); // the pose at the end of this tick: position, yaw and rocking all current
        prevPose = before;
        DeckPhysics.update(this);
        propAngle += (float) (speed() / Math.max(1e-4, spec.maxSpeed()) * .9 + (order() != 0 ? .05 * Math.signum(order()) : 0));
        anchorDrop = Mth.clamp(anchorDrop + (flag(ANCHORED) ? .02f : -.03f), 0, 1);
        if (!level().isClientSide) carryServer(before, pose);
        else if (client != null) client.tick(this, before, pose);
    }

    private void clientTick() {
        for (int i = 0; i < gunBearing.length; i++) {
            prevGunBearing[i] = gunBearing[i];
            prevGunElev[i] = gunElev[i];
            gunBearing[i] += Mth.wrapDegrees(gunTargetB[i] - gunBearing[i]) * .5f;
            gunElev[i] += (gunTargetE[i] - gunElev[i]) * .5f;
        }
        prevClientYaw = clientYaw;
        float target = entityData.get(YAW);
        clientYaw += Mth.wrapDegrees(target - clientYaw) / 3f;
        if (lerpSteps > 0) {
            double nx = getX() + (lerpX - getX()) / lerpSteps, ny = getY() + (lerpY - getY()) / lerpSteps, nz = getZ() + (lerpZ - getZ()) / lerpSteps;
            lerpSteps--;
            setPos(nx, ny, nz);
        } else setBoundingBox(makeBoundingBox());
    }

    @Override public void lerpTo(double x, double y, double z, float yRot, float xRot, int steps, boolean teleport) {
        lerpX = x; lerpY = y; lerpZ = z;
        if (distanceToSqr(x, y, z) > 64) {
            // apply jumps at once, like vanilla: a vessel whose old chunk is no longer ticking on this client would
            // otherwise never run the tick that moves it and stay frozen where it was
            lerpSteps = 0;
            setPos(x, y, z);
            xo = xOld = x; yo = yOld = y; zo = zOld = z;
            pose = null;
            prevPose = null;
            return;
        }
        lerpSteps = Math.max(steps, 3);
    }

    private void serverTick() {
        ServerLevel level = (ServerLevel) level();
        if (tickCount - lastInput > 20) rudderInput = 0;
        if (order() != 0 && tickCount % 20 == 0 && !hasCaptainAboard()) entityData.set(ORDER, 0);
        boolean sinking = flag(SINKING);
        double max = maxSpeed();
        double accelMul = NavalConfig.server(NavalConfig.ACCEL_MULTIPLIER, 1);
        int order = sinking ? 0 : order();
        boolean fuelOk = fuel() > 0 || !NavalConfig.server(NavalConfig.REQUIRE_FUEL, true);
        double target = !fuelOk || flag(ANCHORED) ? 0 : order > 0 ? order / 4.0 * max : order < 0 ? order / 2.0 * spec.reverseSpeed() : 0;
        double speed = speed();
        double accel = spec.accel() * accelMul;
        boolean gaining = Math.abs(target) > Math.abs(speed) && (speed == 0 || Math.signum(target) == Math.signum(speed));
        double rate = gaining ? accel : flag(ANCHORED) ? accel * 1.6 : accel * .55;
        speed += Mth.clamp(target - speed, -rate, rate);
        if (Math.abs(speed) < 1e-4 && target == 0) speed = 0;

        float rudder = rudder();
        rudder += Mth.clamp(rudderInput - rudder, -.035f, .035f);
        double steer = Math.min(1, Math.abs(speed) / (.3 * max + 1e-6));
        double turn = spec.turnRate() * NavalConfig.server(NavalConfig.TURN_MULTIPLIER, 1);
        double targetRate = -rudder * turn * steer * Math.signum(speed);
        float yawRate = (float) (yawRate() + (targetRate - yawRate()) * (2.0 / (12 + spec.mass() / 25)));
        if (Math.abs(yawRate) < 1e-4) yawRate = 0;

        if (fuelOk && order != 0 && NavalConfig.server(NavalConfig.REQUIRE_FUEL, true)) {
            double use = (engineerAboard() ? .9 : 1) * spec.burn() * (.15 + .85 * Math.abs(target) / Math.max(1e-4, order > 0 ? max : spec.reverseSpeed()));
            entityData.set(FUEL, (float) Math.max(0, fuel() - use * NavalConfig.server(NavalConfig.FUEL_USE, 1)));
        }

        // buoyancy: the waterline (local y = 0) settles on the water surface; submarines hold an ordered depth
        double surface = waterSurface(level);
        if (!Double.isNaN(surface)) lastSurface = surface;
        boolean aground = false;
        if (Double.isNaN(surface) && sinking) {
            vy = 0; // a wreck settles on the seabed instead of falling out of the world
            speed *= .8;
        } else if (Double.isNaN(surface)) {
            vy = Math.max(vy - .04, -.6);
            speed *= .8;
            aground = true;
        } else {
            double targetY = surface - (spec.submarine() ? depth() : 0);
            if (sinking) targetY = surface - spec.height() - 2 - sinkTicks * .02;
            double k = .045 / Math.sqrt(Math.max(1, spec.mass() / 100));
            vy += (targetY - getY()) * k;
            vy *= .82;
        }

        float yawDeg = entityData.get(YAW);
        float nextYaw = yawDeg + yawRate;
        Vec3 fwd = new Vec3(-Math.sin(Math.toRadians(nextYaw)), 0, Math.cos(Math.toRadians(nextYaw)));
        double nx = getX() + fwd.x * speed, nz = getZ() + fwd.z * speed, ny = getY() + vy;
        if (speed != 0 || yawRate != 0 || (spec.submarine() && !sinking && Math.abs(vy) > .0001)) {
            VesselPose next = new VesselPose(nx, ny, nz, Math.toRadians(nextYaw), 0, 0);
            Icebreaking.Result ice = spec.icebreaker() > 0 && !sinking ? Icebreaking.open(level, this, next, speed) : Icebreaking.Result.CLEAR;
            Blocker hit = ice == Icebreaking.Result.WORKING ? null : blocked(level, next, speed);
            if (ice == Icebreaking.Result.WORKING || hit != null && hit.ice) {
                // ice never damages the plating: an icebreaker leans on it until it gives way, any other ship simply stops
                speed *= ice == Icebreaking.Result.WORKING ? .82 : 0;
                yawRate = 0;
                nextYaw = yawDeg;
                nx = getX(); nz = getZ();
                if (hit != null && order() != 0 && tickCount - lastIceNote > 100) {
                    lastIceNote = tickCount;
                    for (Entity e : getPassengers()) if (e instanceof ServerPlayer sp && seatKind(sp).equals("helm"))
                        sp.displayClientMessage(Component.translatable("naval.historical_nations_arsenal." + (spec.icebreaker() > 0 ? "ice_held" : "ice_blocked")), true);
                }
            } else if (hit != null) {
                double impact = Math.abs(speed);
                if (impact > .05 && !sinking) {
                    float dmg = (float) (impact * spec.mass() * .08 * NavalConfig.server(NavalConfig.COLLISION_DAMAGE, 1));
                    damageHull(dmg);
                    level.playSound(null, hit.at.x, hit.at.y, hit.at.z, SoundEvents.ZOMBIE_ATTACK_IRON_DOOR, SoundSource.NEUTRAL, (float) Math.min(2, impact * 8), .5f);
                    level.sendParticles(ParticleTypes.SPLASH, hit.at.x, hit.at.y + .5, hit.at.z, 30, .6, .3, .6, .2);
                    if (hit.other != null) hit.other.damageHull(dmg * .7f);
                }
                speed = -speed * .12;
                yawRate = 0;
                nextYaw = yawDeg;
                nx = getX(); nz = getZ();
                if (spec.submarine() && !sinking) {
                    ny = getY();
                    vy = 0;
                    if (!Double.isNaN(surface)) entityData.set(DEPTH, (float)Math.max(0, surface - ny));
                }
                aground |= hit.other == null && hit.below;
            }
        }
        entityData.set(SPEED, (float) speed);
        entityData.set(RUDDER, rudder);
        entityData.set(YAW_RATE, yawRate);
        entityData.set(YAW, Mth.wrapDegrees(nextYaw));
        setYRot(Mth.wrapDegrees(nextYaw));
        setFlag(AGROUND, aground);
        setPos(nx, ny, nz);

        if (tickCount % 10 == 0) setFlag(DOCKED, Math.abs(speed) < .01 && nearQuay(level));
        tickGuns(level);
        tickEngineer();
        if (spec.submarine()) tickSubmarine(level);
        if (sinking && ++sinkTicks > 400) founder(level);
    }

    private static final EntityDataAccessor<Float> NET = SynchedEntityData.defineId(NavalVessel.class, EntityDataSerializers.FLOAT);
    public void net(float amount){entityData.set(NET,amount);}
    public float net(){return entityData.get(NET);}
    public float netRender,netPrevious;
    public boolean powerWinch(){
        float cost=(float)(spec.burn()*1.5*NavalConfig.server(NavalConfig.FUEL_USE,1));
        if(level().isClientSide || fuel()<cost || !spec.fishing())return false;
        entityData.set(FUEL,fuel()-cost);
        return true;
    }
    private int lastCrewInput = -100, lastIceNote = -100;
    public boolean boardCrew(net.minecraft.world.entity.Mob npc,int station) {
        if(level().isClientSide || spec==null || station<0 || station>=spec.stations().size()
                || seatTaken(station) || npc.isPassenger() || flag(SINKING))return false;
        seats.put(npc.getUUID(),station);
        if(!npc.startRiding(this,true)){ seats.remove(npc.getUUID());return false; }
        syncSeats();
        return true;
    }
    public void crewHelm(net.minecraft.world.entity.Mob npc,int step,int turn) {
        if(level().isClientSide || flag(SINKING))return;
        if(npc==null){
            if(getPassengers().stream().anyMatch(e->e instanceof Player && seatKind(e).equals("helm")))return;
            step=turn=0;
        } else if(npc.getVehicle()!=this || !seatKind(npc).equals("helm"))return;
        lastCrewInput=lastInput=tickCount;
        rudderInput=Mth.clamp(turn,-1,1);
        entityData.set(ORDER,Mth.clamp(step,MIN_TELEGRAPH,MAX_TELEGRAPH));
        setFlag(ANCHORED,step==0);
    }
    /** Surface ice here that stops an ordinary ship? */
    public boolean frozen(BlockPos p) { return NavalConfig.server(NavalConfig.ICE_STOPS_SHIPS, true) && ice(p); }
    public boolean ice(BlockPos p) { return Icebreaking.isIce(level().getBlockState(p)); }
    private int crackAt;
    void crackIce(ServerLevel level, Vec3 at) {
        if (tickCount < crackAt) return;
        crackAt = tickCount + 9 + random.nextInt(8);
        level.playSound(null, at.x, at.y, at.z, NavalRegistry.sound("ice_crack"), SoundSource.NEUTRAL, 2.4f, .85f + random.nextFloat() * .3f);
    }

    /** An engineer at the engine post saves a tenth of the fuel and patches the hull from iron ingots in the hold. */
    public boolean engineerAboard() {
        for (Entity e : getPassengers()) if (seatKind(e).equals("engineer")) return true;
        return false;
    }
    private void tickEngineer() {
        if (tickCount % 100 != 0 || health() >= spec.health() || flag(SINKING) || Math.abs(speed()) > .02 || !engineerAboard()) return;
        for (int i = 0; i < cargo.getContainerSize(); i++) if (cargo.getItem(i).is(Items.IRON_INGOT)) {
            cargo.removeItem(i, 1);
            entityData.set(HEALTH, (float) Math.min(spec.health(), health() + spec.health() * .05));
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.ANVIL_USE, SoundSource.NEUTRAL, .4f, 1.3f);
            return;
        }
    }
    private boolean hasCaptainAboard() {
        if(tickCount-lastCrewInput<=12 && getPassengers().stream().anyMatch(e->e instanceof net.minecraft.world.entity.Mob && seatKind(e).equals("helm")))return true;
        for (Entity e : getPassengers()) if (e instanceof ServerPlayer sp && seatKind(e).equals("helm") && mayCommand(sp)) return true;
        return false;
    }

    /** Height of the water surface under the vessel's centre, or NaN without water. Never loads chunks. */
    private double waterSurface(Level level) {
        int bx = Mth.floor(getX()), bz = Mth.floor(getZ());
        if (!level.hasChunkAt(new BlockPos(bx, 0, bz))) return getY();
        int top = Mth.floor(getY() + 2.5), bottom = Mth.floor(getY() - spec.draft() - (spec.submarine() ? spec.maxDepth() + 2 : 1.5));
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(bx, top, bz);
        for (int y = top; y >= bottom; y--) {
            p.setY(y);
            FluidState f = level.getFluidState(p);
            if (f.is(FluidTags.WATER)) {
                // continue up through a full water column to the real surface
                int s = y;
                while (s < y + 64 && level.getFluidState(p.setY(s + 1)).is(FluidTags.WATER)) s++;
                int w = s;
                while (s < w + 4 && Icebreaking.isIce(level.getBlockState(p.setY(s + 1)))) s++;   // ice formed over the water keeps the sea level
                if (s > w) return s + 8 / 9.0;
                p.setY(s);
                return s + level.getFluidState(p).getHeight(level, p);
            }
        }
        return Double.NaN;
    }

    private record Blocker(Vec3 at, NavalVessel other, boolean below, boolean ice) {}

    /** Samples the hull outline at keel, waterline and freeboard heights. Unloaded chunks count as solid. */
    private Blocker blocked(ServerLevel level, VesselPose next, double speed) {
        double half = spec.length() / 2, hb = spec.beam() / 2;
        double bowLen = Math.min(spec.beam() * 1.6, spec.length() * .3);
        double[] heights = spec.submarine() ? new double[]{-spec.draft()+.04, -.6, .3, 1.2}
                                            : new double[]{-spec.draft()+.35, .3, 1.2};
        boolean iceStops = spec.icebreaker() > 0 || NavalConfig.server(NavalConfig.ICE_STOPS_SHIPS, true);
        // compared with a level pose like the next one: pitch from the swell must not count as already being in the ice
        VesselPose here = new VesselPose(getX(), getY(), getZ(), Math.toRadians(entityData.get(YAW)), 0, 0);
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        int n = Math.max(2, (int) Math.ceil(spec.length() / .9));
        for (int i = 0; i <= n; i++) {
            double t = -half + spec.length() * i / n; // evenly spaced, stem and stern posts included
            double w = t > half - bowLen ? hb * Math.max(.08, (half - t) / bowLen) : t < -half + 1 ? hb * .85 : hb;
            for (int side = -1; side <= 1; side += spec.submarine() ? 1 : 2) {
                for (int hi = 0; hi < heights.length; hi++) {
                    Vec3 at = next.toWorld(side * (w - .15), heights[hi], t);
                    p.set(Mth.floor(at.x), Mth.floor(at.y), Mth.floor(at.z));
                    if (!level.isLoaded(p)) return new Blocker(at, null, false, false);
                    BlockState st = level.getBlockState(p);
                    if (hi == 1 && iceStops && !Icebreaking.isIce(st)) {              // the ice sheet lies one block under this sample
                        p.move(0, -1, 0);
                        BlockState low = level.getBlockState(p);
                        if (Icebreaking.isIce(low)) st = low; else p.move(0, 1, 0);
                    }
                    if (Icebreaking.isIce(st)) {
                        // a hull that is already frozen in keeps the ice it overlaps
                        if (Icebreaking.isIce(level.getBlockState(BlockPos.containing(here.toWorld(side * (w - .15), p.getY() + .5 - getY(), t))))) continue;
                        return new Blocker(at, null, false, true);
                    }
                    if (!st.getCollisionShape(level, p).isEmpty() && st.getFluidState().isEmpty()) {
                        // an old position that is already overlapping must not trap the ship: only new contact counts
                        Vec3 now = pose().toWorld(side * (w - .15), heights[hi], t);
                        if (p.equals(BlockPos.containing(now)) && Math.abs(speed) < .02) continue;
                        return new Blocker(at, null, hi == 0, false);
                    }
                }
            }
        }
        for (NavalVessel o : DeckPhysics.vessels(level)) {
            if (o == this || o.spec == null || o.isRemoved()) continue;
            if (o.position().distanceToSqr(next.x, o.getY(), next.z) > Math.pow(spec.halfDiagonal() + o.spec.halfDiagonal(), 2)) continue;
            if (overlaps(next, spec, o.pose(), o.spec) && !overlaps(pose(), spec, o.pose(), o.spec)) return new Blocker(o.position(), o, false, false);
        }
        return null;
    }

    /** Separating-axis test of two hull rectangles in the horizontal plane. */
    static boolean overlaps(VesselPose a, HullSpec sa, VesselPose b, HullSpec sb) {
        if (a.y + sa.height() < b.y - sb.draft() || b.y + sb.height() < a.y - sa.draft()) return false;
        double[][] axes = {{Math.cos(a.yaw), Math.sin(a.yaw)}, {-Math.sin(a.yaw), Math.cos(a.yaw)},
                {Math.cos(b.yaw), Math.sin(b.yaw)}, {-Math.sin(b.yaw), Math.cos(b.yaw)}};
        for (double[] ax : axes) {
            double ra = project(a, sa, ax), rb = project(b, sb, ax);
            double d = Math.abs((b.x - a.x) * ax[0] + (b.z - a.z) * ax[1]);
            if (d > ra + rb) return false;
        }
        return true;
    }
    private static double project(VesselPose p, HullSpec s, double[] ax) {
        double px = Math.cos(p.yaw), pz = Math.sin(p.yaw), fx = -Math.sin(p.yaw), fz = Math.cos(p.yaw);
        return s.beam() / 2 * Math.abs(px * ax[0] + pz * ax[1]) + s.length() / 2 * Math.abs(fx * ax[0] + fz * ax[1]);
    }

    private boolean nearQuay(Level level) {
        VesselPose p = pose();
        BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
        for (double t = -spec.length() / 2 + 1; t < spec.length() / 2 - 1; t += 1.5)
            for (int side = -1; side <= 1; side += 2) {
                Vec3 at = p.toWorld(side * (spec.beam() / 2 + .9), .6, t);
                b.set(Mth.floor(at.x), Mth.floor(at.y), Mth.floor(at.z));
                if (level.isLoaded(b) && (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()
                    || level.getBlockState(b.below()).isFaceSturdy(level,b.below(),net.minecraft.core.Direction.UP))) return true;
            }
        return false;
    }

    private void tickSubmarine(ServerLevel level) {
        double surface = waterSurface(level);
        double maxColumn = spec.maxDepth() + 6.0;
        if (!Double.isNaN(surface)) {
            int bx = Mth.floor(getX()), bz = Mth.floor(getZ());
            int topY = Mth.floor(surface);
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(bx, topY, bz);
            int floorY = level.getMinBuildHeight();
            for (int y = topY; y >= Math.max(level.getMinBuildHeight(), topY - (int) spec.maxDepth() - 10); y--) {
                p.setY(y);
                if (!level.getFluidState(p).is(FluidTags.WATER) && !level.getBlockState(p).getCollisionShape(level, p).isEmpty()) {
                    floorY = y + 1;
                    break;
                }
            }
            maxColumn = Math.max(0, surface - floorY - spec.draft() - 0.12);
        }
        float ordered = depthOrder();
        float targetDepth = (float) Math.min(ordered, maxColumn);
        double frac = Math.abs(speed()) / Math.max(1e-4, maxSpeed());
        float diveRate = (float) (0.045 + 0.065 * frac);
        float cur = depth();
        float next = cur + Mth.clamp(targetDepth - cur, -diveRate, diveRate);
        if (Math.abs(targetDepth - next) < 1e-3f) next = targetDepth;
        entityData.set(DEPTH, Math.max(0f, next));

        float o = oxygen();
        boolean under = next > 1.2f;
        o += under ? -(float) (1.0 / Math.max(200.0, spec.oxygen())) : 0.008f;
        o = Mth.clamp(o, 0f, 1f);
        entityData.set(OXYGEN, o);

        // Keep crew & passengers breathing dry cabin air while oxygen lasts
        if (o > 0f) {
            for (LivingEntity le : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(1.5, 2.5, 1.5))) {
                if (DeckPhysics.inDryCompartment(le) && le.getAirSupply() < le.getMaxAirSupply()) {
                    le.setAirSupply(le.getMaxAirSupply());
                }
            }
        } else if (ordered > 0f) {
            // Emergency ballast blow when air runs out
            entityData.set(DEPTH_ORDER, 0f);
        }

        // Crush-depth hull stress beyond rated maxDepth
        if (next > spec.maxDepth() + 0.25 && tickCount % 20 == 0) {
            float over = (float) (next - spec.maxDepth());
            level.playSound(null, getX(), getY(), getZ(), NavalRegistry.sound("creak"), SoundSource.NEUTRAL, 1.6f, 0.7f);
            damageHull(over * 2.2f);
        }
    }

    private void carryServer(VesselPose before, VesselPose after) {
        if (before == null) return;
        AABB box = getBoundingBox().inflate(1, 3, 1);
        for (Entity e : level().getEntities(this, box, e -> !(e instanceof NavalVessel) && !(e instanceof Player) && !e.isPassenger() && !e.noPhysics)) {
            if (DeckPhysics.aboard(this, before, e, 2.5)) DeckPhysics.carry(e, before, after);
        }
    }

    // ---------------------------------------------------------------- controls and stations

    /** Helm orders from the seated helmsman. rudder: -1 starboard, 0 amidships, +1 port. */
    public void helm(ServerPlayer p, int telegraphDelta, int rudder, boolean anchor, boolean horn) {
        if (!seatKind(p).equals("helm")) return;
        lastInput = tickCount;
        rudderInput = Mth.clamp(rudder, -1, 1);
        if (telegraphDelta != 0) {
            int n = Mth.clamp(order() + Integer.signum(telegraphDelta), MIN_TELEGRAPH, MAX_TELEGRAPH);
            if (n != order()) {
                entityData.set(ORDER, n);
                level().playSound(null, p.getX(), p.getY(), p.getZ(), NavalRegistry.sound("telegraph"), SoundSource.NEUTRAL, .8f, 1f);
            }
        }
        if (anchor) toggleAnchor(p);
        if (horn && tickCount - lastShot > 40) {
            lastShot = tickCount;
            Vec3 at = pose().toWorld(0, spec.height() * .8, spec.length() * .1);
            float big = (float) Mth.clamp(spec.length() / 60, .3, 1.6);
            level().playSound(null, at.x, at.y, at.z, NavalRegistry.sound(big > .9 ? "horn_large" : "horn_small"), SoundSource.NEUTRAL, 4f + big * 4, 1f);
        }
    }

    public void toggleAnchor(Player p) {
        setFlag(ANCHORED, !flag(ANCHORED));
        Vec3 at = pose().toWorld(spec.beam() * .3, .5, spec.length() * .42);
        level().playSound(null, at.x, at.y, at.z, NavalRegistry.sound("anchor"), SoundSource.NEUTRAL, 1.5f, 1f);
        p.displayClientMessage(Component.translatable(flag(ANCHORED) ? "naval.historical_nations_arsenal.anchor_down" : "naval.historical_nations_arsenal.anchor_up"), true);
    }

    public Vec3 stationWorld(HullSpec.Station s) { return pose().toWorld(s.x(), s.y(), s.z()); }

    public boolean stationNear(Player p, String kind, double dist) {
        for (HullSpec.Station s : spec.stations())
            if (s.kind().equals(kind) && stationWorld(s).distanceToSqr(p.getEyePosition()) < dist * dist) return true;
        return false;
    }

    public boolean mayCommand(ServerPlayer p) {
        if (!NavalConfig.server(NavalConfig.PROTECT_VESSELS, true)) return true;
        if (p.hasPermissions(2) && p.isCreative()) return true;
        var reg = VehicleOwnership.get(p.server);
        return reg.entry(getUUID()).map(e -> VehicleOwnership.canUse(p.server, e, p.getUUID())).orElse(false);
    }

    /** Right-click on a station of the hull, already range-checked by the caller. */
    public void useStation(ServerPlayer p, int index) {
        if (spec == null || index < 0 || index >= spec.stations().size() || flag(SINKING)) return;
        HullSpec.Station s = spec.stations().get(index);
        if (stationWorld(s).distanceToSqr(p.getEyePosition()) > 36) return;
        boolean ladder = s.kind().equals("ladder"), info = s.kind().equals("info"), seat = s.kind().startsWith("seat");
        if (!ladder && !info && !seat && !mayCommand(p)) {
            p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.not_authorized"), true);
            return;
        }
        switch (s.kind()) {
            case "helm" -> {
                if (seatTaken(index)) { p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.helm_taken"), true); return; }
                seats.put(p.getUUID(), index);
                syncSeats();
                if (!p.startRiding(this, true)) { seats.remove(p.getUUID()); syncSeats(); return; }
                p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.helm_help"), false);
            }
            case "gun" -> {
                if (s.ref() < 0 || s.ref() >= spec.guns().size()) return;
                if (seatTaken(index)) { p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.gun_taken"), true); return; }
                seats.put(p.getUUID(), index);
                syncSeats();
                if (!p.startRiding(this, true)) { seats.remove(p.getUUID()); syncSeats(); return; }
                p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.gun_help"), false);
            }
            case "cargo" -> {
                if (cargo.getContainerSize() == 0) return;
                int rows = cargo.getContainerSize() / 9;
                MenuType<ChestMenu> type = switch (rows) {
                    case 1 -> MenuType.GENERIC_9x1; case 2 -> MenuType.GENERIC_9x2; case 3 -> MenuType.GENERIC_9x3;
                    case 4 -> MenuType.GENERIC_9x4; case 5 -> MenuType.GENERIC_9x5; default -> MenuType.GENERIC_9x6;
                };
                p.openMenu(new SimpleMenuProvider((id, inv, pl) -> new ChestMenu(type, id, inv, cargo, rows),
                        Component.translatable("naval.historical_nations_arsenal.cargo", Component.translatable(NavalRegistry.nameKey(spec.id())))));
            }
            case "fuel" -> refuel(p);
            case "anchor" -> toggleAnchor(p);
            case "repair" -> repair(p);
            case "ladder" -> {
                Vec3 to = pose().toWorld(s.tx(), s.ty(), s.tz());
                p.teleportTo(to.x, to.y + .05, to.z);
                level().playSound(null, to.x, to.y, to.z, SoundEvents.LADDER_STEP, SoundSource.PLAYERS, 1f, 1f);
            }
            case "info" -> p.displayClientMessage(status(p), false);
            default -> {
                if (seat && dev.zeorez.historicalnationsarsenal.crew.Fares.offer(this,p))return;
                if (seat && !seatTaken(index)) {
                    seats.put(p.getUUID(), index);
                    syncSeats();
                    if (!p.startRiding(this, true)) { seats.remove(p.getUUID()); syncSeats(); }
                }
            }
        }
    }

    boolean boardFromQuay(ServerPlayer player) {
        if (!flag(DOCKED)) return false;
        if(dev.zeorez.historicalnationsarsenal.crew.Fares.offer(this,player))return false;
        return boardPaidSeat(player);
    }
    public boolean boardPaidSeat(ServerPlayer player) {
        if (player.isPassenger() || flag(SINKING) || Math.abs(speed())>.02 || spec==null) return false;
        for(int i=0;i<spec.stations().size();i++) {
            var s=spec.stations().get(i);
            if(!s.kind().startsWith("seat") || seatTaken(i)) continue;
            seats.put(player.getUUID(),i);
            syncSeats();
            if(player.startRiding(this,true)) return true;
            seats.remove(player.getUUID());
            syncSeats();
        }
        return false;
    }

    private boolean seatTaken(int index) {
        for (Entity e : getPassengers()) if (seats.getOrDefault(e.getUUID(), -1) == index) return true;
        return false;
    }

    // ---------------------------------------------------------------- gunnery

    /** Gun index the entity is seated at, or -1. */
    public int gunOf(Entity e) {
        Integer i = seats.get(e.getUUID());
        if (spec == null || i == null || i >= spec.stations().size()) return -1;
        HullSpec.Station s = spec.stations().get(i);
        return s.kind().equals("gun") ? s.ref() : -1;
    }

    public float gunBearing(int i, float partial) { return i < gunBearing.length ? prevGunBearing[i] + Mth.wrapDegrees(gunBearing[i] - prevGunBearing[i]) * partial : 0; }
    public float gunElevation(int i, float partial) { return i < gunElev.length ? Mth.lerp(partial, prevGunElev[i], gunElev[i]) : 0; }
    public float gunBearing(int i) { return i < gunBearing.length ? gunBearing[i] : 0; }
    public float gunElevation(int i) { return i < gunElev.length ? gunElev[i] : 0; }
    /** Game time of the last salvo of mount i (0 = never). */
    public long gunFired(int i) { return i < gunFired.length ? gunFired[i] : 0; }

    /** Current hydraulic recoil distance (blocks) of mount i. */
    public double gunRecoil(int i, float partial) {
        if (spec == null || i < 0 || i >= gunFired.length || gunFired[i] == 0) return 0;
        HullSpec.Gun g = spec.guns().get(i);
        return NavalGunnery.recoil(g, NavalGunnery.Kind.of(g.kind()), (level().getGameTime() + partial) - gunFired[i]);
    }

    /** Visual & physical hull reaction when mount i fires along bearingDeg. */
    public void applyGunRecoilImpulse(int i, float bearingDeg) {
        if (spec == null || i < 0 || i >= spec.guns().size()) return;
        if (i < gunFired.length) gunFired[i] = level().getGameTime();
        HullSpec.Gun gun = spec.guns().get(i);
        NavalGunnery.Kind k = NavalGunnery.Kind.of(gun.kind());
        double weightFactor = 1.0 / Math.sqrt(Math.max(0.6, spec.mass() / 350.0));
        double rad = Math.toRadians(bearingDeg);
        double kick = Math.toRadians(1.15 * k.shake * Math.sqrt(gun.barrels()) * weightFactor);
        recoilRollVel -= (float) (Math.sin(rad) * kick);
        recoilPitchVel -= (float) (Math.cos(rad) * kick * 0.35);
    }

    /** Ticks until mount i may fire again (0 = ready). */
    public int gunReloadLeft(int i) {
        if (spec == null || i >= gunFired.length || gunFired[i] == 0) return 0;
        int reload = (int) Math.round(NavalGunnery.Kind.of(spec.guns().get(i).kind()).reload * NavalConfig.server(NavalConfig.GUN_RELOAD, 1));
        return (int) Math.max(0, gunFired[i] + reload - level().getGameTime());
    }

    /** The seated gunner lays their mount; the server clamps to the arc and traverses at the mount's rate. */
    public void layGun(ServerPlayer p, float bearing, float elevation) {
        int g = gunOf(p);
        if (g < 0 || !mayCommand(p)) return;
        HullSpec.Gun gun = spec.guns().get(g);
        gunTargetB[g] = (float) NavalGunnery.clampBearing(gun, bearing);
        gunTargetE[g] = (float) Mth.clamp(elevation, gun.elevMin(), gun.elevMax());
    }

    private void tickGuns(ServerLevel level) {
        boolean moving = false;
        for (int i = 0; i < gunBearing.length; i++) {
            HullSpec.Gun gun = spec.guns().get(i);
            NavalGunnery.Kind k = NavalGunnery.Kind.of(gun.kind());
            float db;
            if (gun.arcHalf() >= 180) {
                db = Mth.wrapDegrees(gunTargetB[i] - gunBearing[i]);
            } else {
                double mid = gun.arcMid(), half = gun.arcHalf();
                double curRel = Mth.clamp(Mth.wrapDegrees(gunBearing[i] - mid), -half, half);
                double tgtRel = Mth.clamp(Mth.wrapDegrees(gunTargetB[i] - mid), -half, half);
                db = (float) (tgtRel - curRel);
            }
            float de = gunTargetE[i] - gunElev[i];
            if (Math.abs(db) > 1e-3 || Math.abs(de) > 1e-3) {
                // a mount never swings through the dead arc (e.g. across its own superstructure)
                float step = (float) Mth.clamp(db, -k.traverse, k.traverse);
                float next = (float) NavalGunnery.clampBearing(gun, gunBearing[i] + step);
                gunBearing[i] = next;
                gunElev[i] += (float) Mth.clamp(de, -k.elevate, k.elevate);
                gunsDirty = true;
                if (Math.abs(step) > .2f) moving = true;
            }
        }
        if (moving && tickCount >= traverseSoundAt) {
            traverseSoundAt = tickCount + 14;
            level.playSound(null, getX(), getY(), getZ(), NavalRegistry.sound("turret_traverse"), SoundSource.NEUTRAL, .6f, 1f);
        }
        if (gunsDirty && tickCount % 2 == 0) syncGuns();
    }

    private void syncGuns() {
        CompoundTag t = new CompoundTag();
        for (int i = 0; i < gunBearing.length; i++) {
            t.putFloat("b" + i, gunBearing[i]);
            t.putFloat("e" + i, gunElev[i]);
            if (gunFired[i] != 0) t.putLong("f" + i, gunFired[i]);
        }
        entityData.set(GUNS, t);
        gunsDirty = false;
    }

    /** The seated gunner fires a salvo from every barrel of their mount. */
    public void fireGun(ServerPlayer p) {
        int g = gunOf(p);
        if (g < 0 || flag(SINKING) || gunReloadLeft(g) > 0 || !NavalGunnery.canFire(p, this)) return;
        ServerLevel level = (ServerLevel) level();
        HullSpec.Gun gun = spec.guns().get(g);
        if (gun.masked(gunBearing[g])) {
            p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.gun_masked"), true);
            return;
        }
        NavalGunnery.Kind k = NavalGunnery.Kind.of(gun.kind());
        VesselPose pose = pose();
        double spread = switch (k) { case HEAVY -> .0035; case MEDIUM -> .005; case SECONDARY -> .007; case LIGHT -> .012; };
        for (int b = 0; b < gun.barrels(); b++) {
            Vec3 m = NavalGunnery.muzzleLocal(gun, b, gunBearing[g], gunElev[g], 0);
            Vec3 at = pose.toWorld(m.x, m.y, m.z);
            Vec3 dir = NavalGunnery.toWorldDir(pose, NavalGunnery.directionLocal(gunBearing[g], gunElev[g]))
                    .add(random.nextGaussian() * spread, random.nextGaussian() * spread, random.nextGaussian() * spread);
            NavalShell.fire(level, this, p, k, at, dir);
        }
        gunFired[g] = level.getGameTime();
        applyGunRecoilImpulse(g, gunBearing[g]);
        syncGuns();
        NavalPackets.FxFire.send(level, this, g, gunBearing[g], gunElev[g], k);
    }

    public String seatKind(Entity e) {
        Integer i = seats.get(e.getUUID());
        return i == null || spec == null || i >= spec.stations().size() ? "" : spec.stations().get(i).kind();
    }

    /** Fuel units per item. Original gameplay values; a server can override by datapack later. */
    public static int fuelValue(ItemStack st) {
        if (st.is(Items.COAL) || st.is(Items.CHARCOAL)) return 800;
        if (st.is(Items.COAL_BLOCK)) return 7200;
        if (st.is(Items.BLAZE_ROD)) return 1200;
        if (st.is(Items.LAVA_BUCKET)) return 16000;
        return 0;
    }

    private void refuel(ServerPlayer p) {
        ItemStack st = p.getMainHandItem();
        int value = fuelValue(st);
        if (value == 0) {
            p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.fuel_status", Math.round(fuel() / spec.fuelCapacity() * 100)), true);
            return;
        }
        int added = 0;
        while (!st.isEmpty() && fuel() + value <= spec.fuelCapacity() && added < 64) {
            entityData.set(FUEL, fuel() + value);
            if (st.is(Items.LAVA_BUCKET)) { p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.BUCKET)); st = p.getMainHandItem(); added++; break; }
            if (!p.getAbilities().instabuild) st.shrink(1); else { added++; break; }
            added++;
        }
        if (added > 0) level().playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.BUCKET_EMPTY, SoundSource.PLAYERS, .8f, .7f);
        p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.fuel_status", Math.round(fuel() / spec.fuelCapacity() * 100)), true);
    }

    private void repair(ServerPlayer p) {
        ItemStack st = p.getMainHandItem();
        if (!st.is(Items.IRON_INGOT) || health() >= spec.health()) {
            p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.hull_status", Math.round(health() / spec.health() * 100)), true);
            return;
        }
        if (Math.abs(speed()) > .02) { p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.repair_moving"), true); return; }
        if (!p.getAbilities().instabuild) st.shrink(1);
        entityData.set(HEALTH, (float) Math.min(spec.health(), health() + spec.health() * .05));
        level().playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.ANVIL_USE, SoundSource.PLAYERS, .6f, 1.2f);
        p.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.hull_status", Math.round(health() / spec.health() * 100)), true);
    }

    public Component status(ServerPlayer viewer) {
        int slots = usedSlots();
        long capacity=spec.stations().stream().filter(s->s.kind().startsWith("seat")).count();
        long aboard=getPassengers().stream().filter(e->seatKind(e).startsWith("seat")).count();
        var reg = VehicleOwnership.get(viewer.server).entry(getUUID());
        String owner = reg.map(e -> VehicleOwnership.ownerName(viewer.server, e)).orElse("-");
        return Component.translatable("naval.historical_nations_arsenal.status", Component.translatable(NavalRegistry.nameKey(spec.id())), owner,
                Math.round(health() / spec.health() * 100), Math.round(fuel() / spec.fuelCapacity() * 100),
                String.format(java.util.Locale.ROOT, "%.1f", Math.abs(speed()) * 20 * KNOTS_PER_BPS),
                Component.translatable("naval.historical_nations_arsenal.telegraph." + TELEGRAPH[order() - MIN_TELEGRAPH]))
                .append(Component.translatable("naval.historical_nations_arsenal.yard.manifest",slots,cargo.getContainerSize(),aboard,capacity,seats.size()));
    }

    // ---------------------------------------------------------------- damage

    @Override public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide || isInvulnerableTo(source) || spec == null) return false;
        if (source.getEntity() instanceof LivingEntity actor && !NavalGunnery.mayDamage((ServerLevel)level(),actor.getUUID(),this)) return false;
        float scale = source.is(net.minecraft.tags.DamageTypeTags.IS_EXPLOSION) ? 1f : .2f;
        damageHull(amount * scale);
        return true;
    }

    public void damageHull(float amount) {
        if (flag(SINKING) || amount <= 0) return;
        float h = health() - amount;
        entityData.set(HEALTH, Math.max(0, h));
        if (h <= 0) {
            setFlag(SINKING, true);
            entityData.set(ORDER, 0);
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.GENERIC_EXPLODE, SoundSource.NEUTRAL, 4f, .5f);
        }
    }

    private void founder(ServerLevel level) {
        Vec3 at = position();
        // the hull may have settled into the seabed or below it: cargo floats up to where the vessel went down
        double surface = Double.isNaN(lastSurface) ? waterSurface(level) : lastSurface;
        double y = Double.isNaN(surface) ? Math.max(at.y, level.getMinBuildHeight() + 1) : surface + .2;
        for (int i = 0; i < cargo.getContainerSize(); i++) {
            ItemStack st = cargo.removeItemNoUpdate(i);
            if (!st.isEmpty()) Containers.dropItemStack(level, at.x + (random.nextDouble() - .5) * spec.beam(), y, at.z + (random.nextDouble() - .5) * spec.length() * .5, st);
        }
        VehicleOwnership.get(level.getServer()).remove(getUUID());
        discard();
    }

    /** Owner or operator packs a vessel up (shipyard and commands). Returns false if anything is still aboard. */
    public boolean dismantle(ServerLevel level) {
        if (!getPassengers().isEmpty()) return false;
        founder(level);
        return true;
    }

    // ---------------------------------------------------------------- passengers

    @Override protected boolean canAddPassenger(Entity e) {
        int cap = spec == null ? 8 : Math.max(8, spec.stations().size());
        return seats.containsKey(e.getUUID()) && getPassengers().size() < cap;
    }
    @Override public boolean shouldRiderSit() { return false; }
    @Override public LivingEntity getControllingPassenger() { return null; }

    @Override protected void positionRider(Entity e, Entity.MoveFunction move) {
        Integer i = seats.get(e.getUUID());
        if (spec == null || i == null || i >= spec.stations().size()) { super.positionRider(e, move); return; }
        HullSpec.Station s = spec.stations().get(i);
        VesselPose p = level().isClientSide ? computePose(0) : pose();
        double lx = s.tx(), ly = s.ty(), lz = s.tz();
        if (s.kind().equals("gun") && s.ref() >= 0 && s.ref() < spec.guns().size()) {
            HullSpec.Gun g = spec.guns().get(s.ref());
            double back = Math.hypot(s.tx() - g.x(), s.tz() - g.z());
            double rad = Math.toRadians(gunBearing(s.ref()));
            lx = g.x() - Math.sin(rad) * back;
            lz = g.z() - Math.cos(rad) * back;
        }
        Vec3 w = p.toWorld(lx, ly, lz);
        move.accept(e, w.x, w.y, w.z);
        if(e instanceof net.minecraft.world.entity.Mob mob){
            mob.setYRot(yawDegrees());mob.setYBodyRot(yawDegrees());
            if(seatKind(mob).equals("helm"))mob.setYHeadRot(yawDegrees());
        }
    }

    /**
     * Vanilla removes the passenger (and so its seat) before asking for the dismount spot, so the seat is kept here
     * for that call. Without it the rider fell back to the top of the hull bounding box and dropped onto the deck.
     */
    private final Map<UUID, Integer> leaving = new java.util.HashMap<>();

    @Override public Vec3 getDismountLocationForPassenger(LivingEntity e) {
        Integer i = seats.get(e.getUUID());
        if (i == null) i = leaving.remove(e.getUUID());
        if (spec == null) return super.getDismountLocationForPassenger(e);
        if (i == null || i >= spec.stations().size()) {
            // Unseated riders step off amidships onto the main deck.
            return pose().toWorld(0, standingHeight(0, 0, 1.0), 0);
        }
        HullSpec.Station s = spec.stations().get(i);
        return pose().toWorld(s.tx(), standingHeight(s.tx(), s.tz(), s.ty()), s.tz());
    }

    /** Top of the highest hull solid under (x, z) that is not above y + 0.6, so riders land on the floor they use. */
    double standingHeight(double x, double z, double y) {
        double best = Double.NEGATIVE_INFINITY;
        for (HullSpec.Box b : spec.solids())
            if (b.containsXZ(x, z, 0) && b.y1() <= y + .6 && b.y1() > best) best = b.y1();
        return (best == Double.NEGATIVE_INFINITY ? y : best) + .02;
    }

    @Override protected void removePassenger(Entity e) {
        Integer seat = seats.get(e.getUUID());
        super.removePassenger(e);
        if (!level().isClientSide) {
            leaving.clear();
            if (seat != null) leaving.put(e.getUUID(), seat);
            seats.remove(e.getUUID()); syncSeats();
        }
        if (!level().isClientSide && getPassengers().isEmpty()) rudderInput = 0;
    }

    public Map<UUID, Integer> seats() { return seats; }

    // ---------------------------------------------------------------- persistence and misc

    @Override protected void readAdditionalSaveData(CompoundTag tag) {
        entityData.set(SPEC, tag.getString("Hull"));
        applySpec();
        seats.clear();
        CompoundTag saved=tag.getCompound("CrewSeats");
        for(String id:saved.getAllKeys()){
            int i=saved.getInt(id);
            if(spec!=null && i>=0 && i<spec.stations().size())seats.put(UUID.fromString(id),i);
        }
        syncSeats();
        entityData.set(YAW, tag.getFloat("Heading"));
        clientYaw = prevClientYaw = tag.getFloat("Heading");
        entityData.set(FUEL, tag.getFloat("Fuel"));
        entityData.set(HEALTH, tag.contains("Hull_HP") ? tag.getFloat("Hull_HP") : spec == null ? 1 : (float) spec.health());
        entityData.set(DEPTH, tag.getFloat("Depth"));
        entityData.set(DEPTH_ORDER, tag.contains("DepthOrder") ? tag.getFloat("DepthOrder") : tag.getFloat("Depth"));
        entityData.set(OXYGEN, tag.contains("Oxygen") ? tag.getFloat("Oxygen") : 1);
        setFlag(ANCHORED, tag.getBoolean("Anchored"));
        setFlag(SINKING, tag.getBoolean("Sinking"));
        sinkTicks = tag.getInt("SinkTicks");
        if (tag.contains("Cargo")) {
            var list = tag.getList("Cargo", 10);
            for (int i = 0; i < list.size(); i++) {
                CompoundTag c = list.getCompound(i);
                int slot = c.getByte("Slot") & 255;
                if (slot < cargo.getContainerSize()) cargo.setItem(slot, ItemStack.of(c));
            }
        }
    }

    @Override protected void addAdditionalSaveData(CompoundTag tag) {
        CompoundTag saved=new CompoundTag();
        for(Entity e:getPassengers())if(e instanceof net.minecraft.world.entity.Mob && seats.containsKey(e.getUUID()))
            saved.putInt(e.getUUID().toString(),seats.get(e.getUUID()));
        tag.put("CrewSeats",saved);
        tag.putString("Hull", specId());
        tag.putFloat("Heading", entityData.get(YAW));
        tag.putFloat("Fuel", fuel());
        tag.putFloat("Hull_HP", health());
        tag.putFloat("Depth", depth());
        tag.putFloat("DepthOrder", depthOrder());
        tag.putFloat("Oxygen", oxygen());
        tag.putBoolean("Anchored", flag(ANCHORED));
        tag.putBoolean("Sinking", flag(SINKING));
        tag.putInt("SinkTicks", sinkTicks);
        var list = new net.minecraft.nbt.ListTag();
        for (int i = 0; i < cargo.getContainerSize(); i++) {
            ItemStack st = cargo.getItem(i);
            if (st.isEmpty()) continue;
            CompoundTag c = new CompoundTag();
            c.putByte("Slot", (byte) i);
            st.save(c);
            list.add(c);
        }
        tag.put("Cargo", list);
    }

    /** Admin/test: put the vessel on a heading, dead in the water, rudder amidships. */
    public void setHeadingForAdmin(float yawDeg) {
        entityData.set(YAW, Mth.wrapDegrees(yawDeg));
        entityData.set(YAW_RATE, 0f);
        entityData.set(SPEED, 0f);
        entityData.set(RUDDER, 0f);
        rudderInput = 0;
        setYRot(Mth.wrapDegrees(yawDeg));
        setBoundingBox(makeBoundingBox());
        pose = null;
        prevPose = null;
    }

    public void setFuelForAdmin(float f) { entityData.set(FUEL, f); }
    public void setHealthForAdmin(float h) { entityData.set(HEALTH, h); setFlag(SINKING, false); sinkTicks = 0; }

    public void setDepthOrder(float d) {
        if (spec != null && spec.submarine()) entityData.set(DEPTH_ORDER, Mth.clamp(d, 0f, (float) spec.maxDepth() + 4f));
    }
    public void setDepthImmediateForAdmin(float d) {
        if (spec != null && spec.submarine()) {
            float c = Mth.clamp(d, 0f, (float) spec.maxDepth() + 4f);
            entityData.set(DEPTH, c);
            entityData.set(DEPTH_ORDER, c);
        }
    }

    @Override public void onAddedToWorld() { super.onAddedToWorld(); DeckPhysics.add(this); }
    @Override public void onRemovedFromWorld() {
        super.onRemovedFromWorld();
        DeckPhysics.remove(this);
        if (level().isClientSide && client != null) client.removed(this);
    }

    @Override public boolean isPickable() { return false; }
    @Override public boolean canBeCollidedWith() { return false; }
    @Override public boolean isPushable() { return false; }
    @Override public boolean fireImmune() { return true; }
    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 512 * 512; }
    @Override public boolean isNoGravity() { return true; }
    @Override public void push(Entity e) {}
    @Override public boolean displayFireAnimation() { return false; }
    @Override public net.minecraft.network.protocol.Packet<net.minecraft.network.protocol.game.ClientGamePacketListener> getAddEntityPacket() {
        return new net.minecraft.network.protocol.game.ClientboundAddEntityPacket(this);
    }

    public List<Integer> stationsOfKind(String kind) {
        var out = new ArrayList<Integer>();
        if (spec != null) for (int i = 0; i < spec.stations().size(); i++) if (spec.stations().get(i).kind().equals(kind)) out.add(i);
        return out;
    }
}
