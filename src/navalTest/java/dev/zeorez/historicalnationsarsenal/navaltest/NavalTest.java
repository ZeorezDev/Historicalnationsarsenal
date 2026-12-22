package dev.zeorez.historicalnationsarsenal.navaltest;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.naval.NavalShell;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.naval.VesselPose;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Scripted naval engine test in a disposable flat world (-PhnaNavalTest). The server half builds a basin, launches
 * the prototype tug through the real kit item and measures physics; NavalTestClient presses the real keys at the helm,
 * walks the decks and takes screenshots. Results are logged as "[naval] PASS|FAIL ...".
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID)
public final class NavalTest {
    static final boolean ON = Boolean.getBoolean("hna.navalTest");
    static final int PHASE2 = Integer.getInteger("hna.navalPhase", 1);
    static final String HULL = System.getProperty("hna.navalHull", "de_harbour_tug");
    /** -Dhna.trialNation=su runs the crew, ferry and port trials with the Soviet counterpart of each German hull. */
    static String hull(String de) {
        if (!"su".equals(System.getProperty("hna.trialNation"))) return de;
        return switch (de) { case "de_trawler" -> "su_trawler_rt"; case "de_ferry" -> "su_moskvitch"; case "de_uboot_viic" -> "su_shchuka"; case "de_harbour_tug" -> "su_harbour_tug"; case "de_s100" -> "su_mo4"; case "de_bismarck" -> "su_marat"; default -> throw new IllegalArgumentException(de); };
    }
    static final int X0 = -40, X1 = 40, Z0 = -24, Z1 = 110, FLOOR = -63, TOP = -60;
    public static volatile String phase = "";
    public static volatile int age;
    public static volatile NavalVessel vessel, targetVessel;
    static int t, passes, fails;
    static final List<String> failed = new ArrayList<>();
    static FakePlayer stranger;
    static net.minecraft.world.entity.decoration.ArmorStand stand;
    static Vec3 mark;
    static float markYaw;
    static double peak;
    static int reach90 = -1;

    static void check(boolean pass, String label, Object... detail) {
        String d = detail.length == 0 ? "" : " " + java.util.Arrays.toString(detail);
        HistoricalNationsArsenal.LOGGER.info("[naval] {} {}{}", pass ? "PASS" : "FAIL", label, d);
        if (pass) passes++; else { fails++; failed.add(label); }
    }
    static void log(String fmt, Object... a) { HistoricalNationsArsenal.LOGGER.info("[naval] " + fmt, a); }
    static void go(String p) { phase = p; age = 0; log("phase {}", p); }

    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent e) {
        if (!ON || e.phase != TickEvent.Phase.END) return;
        var players = e.getServer().getPlayerList().getPlayers();
        if (players.isEmpty()) return;
        ServerPlayer p = players.get(0);
        ServerLevel level = p.serverLevel();
        t++;
        age++;
        if (PHASE2 == 11) { CrewTrial.server(p,level); return; }
        if (PHASE2 == 7) { navyInfo(p, level); return; }
        if (PHASE2 == 5) { FleetTrial.server(p,level); return; }
        if (PHASE2 == 4) { gallery(p,level); return; }
        if (PHASE2 == 2) { phase2(p, level); return; }
        if (PHASE2 == 3) { phase3(p, level); return; }
        switch (phase) {
            case "" -> { if (t > 20) setup(p, level); }
            case "settle" -> { if (age == 60) settle(level); }
            case "helm" -> helm(p, level);
            case "carry" -> carry(p, level);
            case "walk" -> {
                if (age == 1) { // between the tow post and the aft door
                    Vec3 at = vessel.pose().fromFrame(0, 1.02, -2.71);
                    p.connection.teleport(at.x, at.y, at.z, vessel.yawDegrees(), 10);
                }
                if (age > 420) go("ladder");
            }
            case "ladder" -> ladder(p, level);
            case "collide" -> collide(p, level);
            case "fuel" -> fuel(p, level);
            case "sink" -> sink(p, level);
            case "persist" -> persist(p, level);
            case "done" -> { if (age == 1) summary(); }
            default -> {}
        }
    }

    static double surface(ServerLevel level, double x, double z) {
        BlockPos b = BlockPos.containing(x, TOP, z);
        return b.getY() + level.getFluidState(b).getHeight(level, b);
    }

    static void setup(ServerPlayer p, ServerLevel level) {
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, level.getServer());
        level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, level.getServer());
        level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, level.getServer());
        level.setDayTime(3000);
        level.setWeatherParameters(6000, 0, false, false);
        for (NavalVessel v : new ArrayList<>(DeckPhysics.vessels(level))) v.discard();
        // items left in the saved world by an earlier run would spoil the "nothing created" cargo check
        for (var it : level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(X0 - 8, FLOOR - 8, Z0 - 8, X1 + 8, TOP + 40, Z1 + 8))) it.discard();
        BlockState water = Blocks.WATER.defaultBlockState(), stone = Blocks.STONE_BRICKS.defaultBlockState(), air = Blocks.AIR.defaultBlockState();
        BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
        for (int x = X0 - 1; x <= X1 + 1; x++) for (int z = Z0 - 1; z <= Z1 + 1; z++) {
            boolean rim = x < X0 || x > X1 || z < Z0 || z > Z1;
            for (int y = FLOOR; y <= TOP + 4; y++) {
                b.set(x, y, z);
                BlockState s = y <= TOP ? (rim ? stone : water) : (rim && y == TOP + 1 ? stone : air);
                level.setBlock(b, s, 2 | 16);
            }
        }
        // a quay on the west side at deck height (top surface 1 block above the water) and a far wall for collisions
        for (int x = X0; x <= X0 + 3; x++) for (int z = 0; z <= 30; z++) for (int y = FLOOR; y <= TOP + 1; y++) level.setBlock(b.set(x, y, z), stone, 2 | 16);
        for (int x = -6; x <= 6; x++) for (int y = FLOOR; y <= TOP + 3; y++) level.setBlock(b.set(x, y, Z1 - 6), stone, 2 | 16);
        p.setGameMode(GameType.CREATIVE);
        p.connection.teleport(0.5, TOP + 2, Z0 - 0.5, 0, 35);
        // launch checks through the real kit item
        ItemStack kit = new ItemStack(NavalRegistry.KITS.get(HULL).get());
        p.setItemInHand(InteractionHand.MAIN_HAND, kit);
        p.connection.teleport(0.5, TOP + 2, Z0 - 0.5, 180, 35);
        kit.getItem().use(level, p, InteractionHand.MAIN_HAND);
        check(DeckPhysics.vessels(level).isEmpty(), "launch refused when aiming at land");
        p.setGameMode(GameType.SURVIVAL);
        p.setYRot(0); p.setXRot(35);
        p.connection.teleport(0.5, TOP + 2, Z0 - 0.5, 0, 35);
        kit.getItem().use(level, p, InteractionHand.MAIN_HAND);
        check(DeckPhysics.vessels(level).isEmpty() && !p.getMainHandItem().isEmpty(), "survival launch without shipyard refused, kit kept");
        p.setGameMode(GameType.CREATIVE);
        p.setYRot(0); p.setXRot(35);
        kit.getItem().use(level, p, InteractionHand.MAIN_HAND);
        vessel = DeckPhysics.vessels(level).stream().findFirst().orElse(null);
        check(vessel != null && vessel.specId().equals(HULL), "creative launch on open water");
        if (vessel == null) { go("done"); return; }
        check(VehicleOwnership.get(level.getServer()).entry(vessel.getUUID()).map(en -> en.owner().equals(p.getUUID())).orElse(false), "vessel registered to the launching player");
        kit.getItem().use(level, p, InteractionHand.MAIN_HAND);
        check(DeckPhysics.vessels(level).size() == 1, "second launch onto the first hull refused");
        HullSpec s = vessel.spec();
        log("hull {} length {} beam {} draft {} at {} yaw {}", s.id(), s.length(), s.beam(), s.draft(), vessel.position(), vessel.yawDegrees());
        p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        stranger = FakePlayerFactory.get(level, new GameProfile(UUID.nameUUIDFromBytes("hna-naval-stranger".getBytes()), "NavalStranger"));
        go("settle");
    }

    static void settle(ServerLevel level) {
        NavalVessel v = vessel;
        double surf = surface(level, v.getX(), v.getZ());
        VesselPose pose = v.pose();
        check(Math.abs(v.getY() - surf) < .06, "buoyancy: waterline settles on the surface", v.getY(), surf);
        check(Math.abs(Math.toDegrees(pose.roll)) < 3 && Math.abs(Math.toDegrees(pose.pitch)) < 3, "rest attitude small",
                Math.toDegrees(pose.pitch), Math.toDegrees(pose.roll));
        // a stranger may not take the helm
        int helm = v.stationsOfKind("helm").get(0);
        stranger.setPos(v.stationWorld(v.spec().stations().get(helm)).add(0, -1.2, 0));
        v.useStation(stranger, helm);
        check(stranger.getVehicle() == null, "stranger refused at the helm");
        Vec3 deck = v.pose().toWorld(1.3, 1.1, -5.2);
        stand = new net.minecraft.world.entity.decoration.ArmorStand(level, deck.x, deck.y, deck.z);
        stand.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new ItemStack(Items.LEATHER_HELMET));
        level.addFreshEntity(stand);
        go("helm");
    }

    static void helm(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        int helm = v.stationsOfKind("helm").get(0);
        if (age == 2) {
            Vec3 at = v.stationWorld(v.spec().stations().get(helm));
            p.connection.teleport(at.x, at.y - 1.2, at.z - .5, v.yawDegrees(), 10);
        }
        if (age == 5) {
            v.useStation(p, helm);
            check(p.getVehicle() == v && v.seatKind(p).equals("helm"), "owner takes the helm through the station");
            mark = v.position(); markYaw = v.yawDegrees();
        }
        // client presses W three times at age 20..40 (full ahead), holds A from 260 to 380, presses S three times at 400
        if (age > 20 && age <= 260) {
            peak = Math.max(peak, v.speed());
            if (reach90 < 0 && v.speed() > v.maxSpeed() * .75 * .9) reach90 = age - 20;
            if (age % 40 == 0) log("speed {} order {} fuel {} pos {}", String.format("%.4f", v.speed()), v.order(), v.fuel(), v.position());
        }
        if (age == 255) {
            check(v.order() == 3, "three W presses = full ahead", v.order());
            check(peak > v.maxSpeed() * .7 && peak <= v.maxSpeed() * .76, "accelerates to the full-ahead speed", peak, v.maxSpeed());
            check(reach90 > 40, "acceleration is gradual (ticks to 90%)", reach90);
            double moved = v.position().subtract(mark).horizontalDistance();
            check(moved > 20, "made way under helm orders", moved);
            Vec3 f = v.pose().forward();
            Vec3 d = v.position().subtract(mark).normalize();
            check(f.dot(d) > .95, "moves along its heading", f.dot(d));
            markYaw = v.yawDegrees();
        }
        if (age == 300) check(v.rudder() > .9, "rudder swings gradually to port", v.rudder());
        if (age == 380) {
            float dy = net.minecraft.util.Mth.wrapDegrees(v.yawDegrees() - markYaw);
            check(dy < -20, "port rudder turns to port (yaw decreases)", dy);
            check(Math.abs(Math.toDegrees(v.heel())) > .3, "heel while turning", Math.toDegrees(v.heel()));
        }
        if (age == 400) { mark = v.position(); peak = v.speed(); }
        if (age == 420) check(v.order() == 0, "three S presses = stop", v.order());
        if (age == 640) {
            double glide = v.position().subtract(mark).horizontalDistance();
            check(Math.abs(v.speed()) < .02, "comes to rest after stop", v.speed());
            check(glide > 4, "heavy hull glides on after stop", glide);
        }
        if (age == 660) check(v.flag(NavalVessel.ANCHORED), "X drops the anchor");
        if (age == 700) {
            check(p.getVehicle() == null, "sneak leaves the helm");
            go("carry");
        }
    }

    /** The stranger is made a named driver and runs the ship while the real player stands on the aft deck. */
    static void carry(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        if (age == 1) {
            var reg = VehicleOwnership.get(level.getServer());
            reg.entry(v.getUUID()).ifPresent(en -> { en.drivers().add(stranger.getUUID()); reg.setDirty(); });
            v.toggleAnchor(p);
            Vec3 sl = v.pose().toFrame(stand.getX(), stand.getY(), stand.getZ());
            v.teleportTo(-8.5, v.getY(), 45.5);
            VesselPose np = v.computePose(0);
            Vec3 sw = np.fromFrame(sl.x, sl.y, sl.z);
            stand.teleportTo(sw.x, sw.y, sw.z);
            int helm = v.stationsOfKind("helm").get(0);
            Vec3 at = np.toWorld(v.spec().stations().get(helm).x(), v.spec().stations().get(helm).y(), v.spec().stations().get(helm).z());
            stranger.setPos(at.x, at.y - 1.2, at.z);
            v.useStation(stranger, helm);
            check(stranger.getVehicle() == v, "named driver admitted at the helm");
        }
        if (age == 20) {
            Vec3 deck = v.pose().toWorld(0, 1.05, -4.3);
            p.connection.teleport(deck.x, deck.y, deck.z, v.yawDegrees(), 15);
        }
        if (age == 40) for (int i = 0; i < 2; i++) v.helm(stranger, 1, 0, false, false);
        if (age >= 140) v.helm(stranger, 0, 1, false, false);
        if (age == 300) go("walk");
    }

    static void ladder(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        if (age == 1) {
            for (int i = 0; i < 3; i++) v.helm(stranger, -1, 0, false, false);
            v.helm(stranger, 0, 0, false, false);
            int up = v.stationsOfKind("ladder").get(0);
            HullSpec.Station s = v.spec().stations().get(up);
            Vec3 foot = v.pose().toWorld(s.x(), 1.05, s.z() - .6);
            p.connection.teleport(foot.x, foot.y, foot.z, v.yawDegrees(), 0);
        }
        if (age == 5) {
            int up = v.stationsOfKind("ladder").get(0);
            v.useStation(p, up);
            Vec3 l = v.pose().toFrame(p.getX(), p.getY(), p.getZ());
            check(Math.abs(l.y - v.spec().stations().get(up).ty()) < .3, "ladder station lifts the player to the boat deck", l);
        }
        if (age == 60) {
            Vec3 l = v.pose().toFrame(p.getX(), p.getY(), p.getZ());
            check(l.y > 3.3 && Math.abs(l.x) < 1.8 && l.z > -2.7, "player stays on the boat deck", l);
            Vec3 sl = v.pose().toFrame(stand.getX(), stand.getY(), stand.getZ());
            check(DeckPhysics.aboard(v, v.pose(), stand, .3) && Math.abs(sl.y - 1.0) < .2, "armor stand (server entity) carried on deck through all manoeuvres", sl);
            go("collide");
        }
    }

    static void collide(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        if (age == 1) {
            p.stopRiding();
            p.connection.teleport(14, TOP + 8, Z1 - 30, 150, 25);
            v.teleportTo(0.5, v.getY(), Z1 - 6 - v.spec().length() / 2 - 14);
            v.setHeadingForAdmin(0);
            v.setHealthForAdmin((float) v.spec().health());
            for (int i = 0; i < 4; i++) v.helm(stranger, 1, 0, false, false);
            mark = null;
        }
        if (age % 40 == 0) log("collide age {} pos {} yaw {} speed {} hp {} order {} helm {}", age, v.position(), v.yawDegrees(), v.speed(), v.health(), v.order(), stranger.getVehicle() == v);
        if (age > 1 && age < 400 && v.health() < v.spec().health() && mark == null) {
            mark = v.position();
            log("struck at age {} hp {} speed {}", age, v.health(), v.speed());
        }
        if (age == 400) {
            double bow = v.pose().toWorld(0, 0, v.spec().length() / 2).z;
            check(mark != null, "wall strike detected and hull damaged", v.health());
            check(bow < Z1 - 6 + .3, "bow did not pass into the wall", bow);
            for (int i = 0; i < 6; i++) v.helm(stranger, -1, 0, false, false);
            go("fuel");
        }
    }

    static void fuel(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        if (age == 1) {
            v.teleportTo(0.5, v.getY(), 20);
            v.setHeadingForAdmin(0);
            v.setFuelForAdmin(60);
            for (int i = 0; i < 3; i++) v.helm(stranger, 1, 0, false, false);
        }
        if (age == 260) {
            check(v.fuel() == 0, "fuel is consumed while making way", v.fuel());
            check(Math.abs(v.speed()) < .01, "dry bunkers: the hull coasts to a stop", v.speed());
            int f = v.stationsOfKind("fuel").get(0);
            Vec3 at = v.stationWorld(v.spec().stations().get(f));
            p.connection.teleport(at.x, at.y + .2, at.z - .6, v.yawDegrees(), 60);
            p.setGameMode(GameType.SURVIVAL);
            p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.COAL, 10));
        }
        if (age == 265) {
            int f = v.stationsOfKind("fuel").get(0);
            v.useStation(p, f);
            check(p.getMainHandItem().isEmpty() && Math.abs(v.fuel() - 8000) < 1, "ten coal bunkered at the fuel station", v.fuel());
            p.setGameMode(GameType.CREATIVE);
            for (int i = 0; i < 3; i++) v.helm(stranger, -1, 0, false, false);
            go("sink");
        }
    }

    static void sink(ServerPlayer p, ServerLevel level) {
        if (age == 1) {
            NavalVessel w = NavalRegistry.VESSEL.get().create(level);
            w.setPos(25.5, surface(level, 25.5, 60.5), 60.5);
            w.setup(vessel.spec(), 0);
            level.addFreshEntity(w);
            w.cargo().setItem(0, new ItemStack(Items.IRON_INGOT, 5));
            w.damageHull(9999);
            check(w.flag(NavalVessel.SINKING), "hull at zero starts sinking");
        }
        if (age == 440) {
            long left = DeckPhysics.vessels(level).stream().filter(x -> x != vessel).count();
            long ingots = level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(25.5, -64, 60.5, 25.5, -50, 60.5).inflate(12))
                    .stream().filter(i -> i.getItem().is(Items.IRON_INGOT)).mapToInt(i -> i.getItem().getCount()).sum();
            check(left == 0, "sunk vessel removed");
            check(ingots == 5, "its physical cargo floats free, nothing created", ingots);
            if (ingots != 5) for (var it : level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, p.getBoundingBox().inflate(200)))
                log("item {} at {}", it.getItem(), it.position());
            go("persist");
        }
    }

    static void persist(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        if (age == 1) {
            for (int i = 0; i < 8 && v.order() != 0; i++) v.helm(stranger, -Integer.signum(v.order()), 0, false, false);
            stranger.stopRiding();
        }
        if (age == 40) {
            v.cargo().setItem(3, new ItemStack(Items.OAK_LOG, 17));
            v.toggleAnchor(p);
            try {
                Files.writeString(Path.of("naval-persist.txt"), v.getUUID() + " " + v.fuel() + " " + v.health());
            } catch (java.io.IOException ex) { throw new RuntimeException(ex); }
            log("persist record {} fuel {} hp {}", v.getUUID(), v.fuel(), v.health());
            net.minecraft.nbt.CompoundTag probe = new net.minecraft.nbt.CompoundTag();
            log("persist probe pos {} saved {} encodeId {} removed {} reason {} passengers {} inLevel {} savedOk {}", v.position(), v.shouldBeSaved(),
                    v.getEncodeId(), v.isRemoved(), v.getRemovalReason(), v.getPassengers(), level.getEntity(v.getUUID()) == v, v.save(probe));
            level.getServer().saveEverything(false, true, true);
        }
        if (age == 60) go("done");
    }

    static void phase2(ServerPlayer p, ServerLevel level) {
        if (t <= 3) {
            int n = 0;
            for (var en : level.getAllEntities()) if (en instanceof NavalVessel) n++;
            log("phase2 tick {} player {} vessels(all) {} idx {}", t, p.position(), n, DeckPhysics.vessels(level).size());
        }
        if (t % 20 == 0 && t < 400 && !phase.equals("done")) {
            try {
                String[] rec = Files.readString(Path.of("naval-persist.txt")).split(" ");
                UUID id = UUID.fromString(rec[0]);
                NavalVessel v = DeckPhysics.vessels(level).stream().filter(x -> x.getUUID().equals(id)).findFirst().orElse(null);
                log("phase2 t {} player {} vessels {} entity {}", t, p.position(), DeckPhysics.vessels(level).size(), level.getEntity(id));
                if (v == null && t < 380) return;
                check(v != null, "vessel exists after restart with the same UUID", id);
                if (v != null) {
                    check(Math.abs(v.fuel() - Float.parseFloat(rec[1])) < 1 && Math.abs(v.health() - Float.parseFloat(rec[2])) < .1, "fuel and hull kept", v.fuel(), v.health());
                    check(v.cargo().getItem(3).is(Items.OAK_LOG) && v.cargo().getItem(3).getCount() == 17, "cargo kept");
                    check(v.flag(NavalVessel.ANCHORED), "anchor state kept");
                    check(VehicleOwnership.get(level.getServer()).entry(id).isPresent(), "ownership kept");
                    check(v.order() == 0, "unmanned vessel comes back with engines stopped");
                }
            } catch (java.io.IOException ex) { check(false, "persist record missing"); }
            go("done");
        }
        if (phase.equals("done") && age == 1) summary();
    }

    @SubscribeEvent public static void joined(net.minecraftforge.event.entity.EntityJoinLevelEvent e) {
        if (ON && e.getEntity() instanceof NavalVessel v && !e.getLevel().isClientSide) log("vessel joined {} at {} loaded-from-disk {}", v.getUUID(), v.position(), e.loadedFromDisk());
    }
    @SubscribeEvent public static void left(net.minecraftforge.event.entity.EntityLeaveLevelEvent e) {
        if (ON && e.getEntity() instanceof NavalVessel v && !e.getLevel().isClientSide) log("vessel left {} at {} removed {}", v.getUUID(), v.position(), v.getRemovalReason());
    }

    // ------------------------------------------------------------------ phase 7: the navy in HNC's /n info (needs -PhnaCorePreview)
    static final List<java.util.UUID> navyEntries = new ArrayList<>();
    static java.util.UUID navyNation;
    static int navyAt;
    static void navyInfo(ServerPlayer p, ServerLevel level) {
        var server = level.getServer();
        if (navyAt == 0 && t >= 30 && t % 40 == 30) {
            var data = dev.zeorez.historicalnations.core.WorldRegistry.get(server);
            var n = data.getPlayerNation(p.getUUID());
            if (n.isEmpty() && t < 1200) {
                // the real commands: HNC founds towns only with territory at the player's position, once its atlas has loaded
                var src = p.createCommandSourceStack();
                if (data.getPlayerTown(p.getUUID()).isEmpty()) {
                    dev.zeorez.historicalnations.geography.SettlementAtlas.City city = null;
                    try {
                        var atlas = dev.zeorez.historicalnations.geography.Geography.get(server).atlas();
                        var found = atlas.search("Kiel", 5);
                        city = found.isEmpty() ? atlas.byId(788886) : found.get(0);
                    } catch (Exception loading) { log("atlas not ready: {}", loading.getMessage()); return; }
                    if (city == null) { log("no test settlement in the atlas"); return; }
                    p.teleportTo(level, city.x() + .5, 90, city.z() + .5, 0, 0);
                    dev.zeorez.historicalnations.core.GoldCosts.giveGold(p, 200);
                    server.getCommands().performPrefixedCommand(src, "town create");
                    server.getCommands().performPrefixedCommand(src, "town create confirm");
                }
                if (data.getPlayerTown(p.getUUID()).isPresent()) server.getCommands().performPrefixedCommand(src, "nation create Testland");
                return;
            }
            check(n.isPresent(), "a test nation exists", n);
            navyAt = t;
            if (n.isEmpty()) { navyNation = null; go("done"); summary(); return; }
            navyNation = n.get().id();
            var reg = VehicleOwnership.get(server);
            java.util.function.BiConsumer<VehicleOwnership.Kind, Object[]> add = (k, a) -> {
                java.util.UUID id = java.util.UUID.randomUUID();
                reg.put(id, new VehicleOwnership.Entry(k, (java.util.UUID) a[0], new java.util.LinkedHashSet<>(), (String) a[1], 0));
                navyEntries.add(id);
            };
            add.accept(VehicleOwnership.Kind.STATE, new Object[]{navyNation, "naval:de_z1_1934"});
            add.accept(VehicleOwnership.Kind.STATE, new Object[]{navyNation, "naval:de_z23_1936a"});
            add.accept(VehicleOwnership.Kind.STATE, new Object[]{navyNation, "naval:de_bismarck"});
            add.accept(VehicleOwnership.Kind.STATE, new Object[]{navyNation, "naval:de_uboot_viic"});
            // must not count: a private vessel, another nation's vessel, a land vehicle of this nation
            add.accept(VehicleOwnership.Kind.PRIVATE, new Object[]{p.getUUID(), "naval:de_bismarck"});
            add.accept(VehicleOwnership.Kind.STATE, new Object[]{java.util.UUID.randomUUID(), "naval:de_s100"});
            add.accept(VehicleOwnership.Kind.STATE, new Object[]{navyNation, "mts:hna_german_vehicles:tiger"});
            var rows = dev.zeorez.historicalnations.api.NationInfoRegistry.collect(server, n.get());
            var m = new java.util.LinkedHashMap<String, String>();
            for (var r : rows) m.put(r.key(), r.value());
            log("nation info rows {}", m);
            check("4".equals(m.get("navy")), "navy total counts only this nation's state vessels", m.get("navy"));
            check("2".equals(m.get("navy_destroyer")), "two destroyers", m.get("navy_destroyer"));
            check("1".equals(m.get("navy_battleship")), "one battleship", m.get("navy_battleship"));
            check("1".equals(m.get("navy_submarine")), "one submarine", m.get("navy_submarine"));
            check(!m.containsKey("navy_fast_attack") && !m.containsKey("navy_other"), "other nations and land vehicles are left out", m.keySet());
            var lang = net.minecraft.locale.Language.getInstance();
            check(lang.has("hn.panel.navy") && lang.has("hn.panel.navy_destroyer"), "labels are translated");
        }
        if (navyNation == null || navyAt == 0) return;
        if (t == navyAt + 10) {
            go("panel");
            server.getCommands().performPrefixedCommand(p.createCommandSourceStack(), "n info");
        }
        if (t == navyAt + 110) {
            var reg = VehicleOwnership.get(server);
            navyEntries.forEach(reg::remove);
            var empty = dev.zeorez.historicalnations.api.NationInfoRegistry.collect(server, dev.zeorez.historicalnations.core.WorldRegistry.get(server).getNationById(navyNation).orElseThrow());
            check(empty.stream().anyMatch(r -> r.key().equals("navy") && r.value().equals("@none")), "a nation without vessels shows none", empty);
            go("done");
            summary();
        }
    }

    static void summary() {
        log("SUMMARY {} passed, {} failed {}", passes, fails, failed);
    }

    // ------------------------------------------------------------------ phase 3: Type 1934 destroyer, wakes & gunnery
    /** Every hull, or only those named in -Dhna.fleet: the full gallery now lives in phase 5. */
    static final List<HullSpec> fleet = HullSpec.all().values().stream().filter(h -> FleetTrial.IDS.isEmpty() || FleetTrial.IDS.contains(h.id())).collect(java.util.stream.Collectors.toCollection(ArrayList::new));
    static int galleryIndex;
    static void gallery(ServerPlayer player, ServerLevel level) {
        if (t < 35) return;
        if (phase.isEmpty()) {
            player.setGameMode(GameType.SPECTATOR);
            player.connection.teleport(-22,-34,35,0,12);
            level.setDayTime(3200);
            level.setWeatherParameters(100000,0,false,false);
            for (var old : new ArrayList<>(DeckPhysics.vessels(level))) old.discard();
            BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
            for (int x=-63;x<=63;x++) for (int z=-55;z<=127;z++) {
                boolean wall = Math.abs(x)==63 || z==-55 || z==127;
                for (int y=-59;y<=-45;y++) level.setBlock(pos.set(x,y,z),
                    (wall || y==-59 ? Blocks.STONE_BRICKS : Blocks.WATER).defaultBlockState(),18);
            }
            go("ready");
        } else if (phase.equals("ready") && age>35 || phase.startsWith("fleet_") && age>=24) {
            if (vessel!=null) vessel.discard();
            boolean dive=galleryIndex==fleet.size();
            var s = dive ? HullSpec.get("de_uboot_viic") : fleet.get(galleryIndex++);
            vessel=NavalRegistry.VESSEL.get().create(level);
            vessel.setPos(.5,-44.11,36.5);
            vessel.setup(s,0);
            check(level.addFreshEntity(vessel) && !s.rooms().isEmpty(),s.id()+" spawn and rooms");
            go(dive ? "submerge" : "fleet_"+s.id());
            if (dive) {
                stranger=FakePlayerFactory.get(level,new GameProfile(UUID.nameUUIDFromBytes("hna-dive".getBytes()),"DiveTest"));
                VehicleOwnership.get(player.server).registerPlaced(vessel.getUUID(),stranger.getUUID(),s.id()+"_kit",level.getGameTime());
                int helm=vessel.stationsOfKind("helm").get(0);
                stranger.setPos(vessel.stationWorld(s.stations().get(helm)).add(0,-1,0));
                vessel.useStation(stranger,helm);
                check(stranger.getVehicle()==vessel && vessel.seatKind(stranger).equals("helm"),"VIIC helm boarding");
                level.setBlock(new BlockPos(0,-50,44),Blocks.STONE.defaultBlockState(),18);
                vessel.setDepthOrder(8);
            }
        } else if (phase.equals("submerge") && age==135) {
            check(vessel.getY()>-47.5 && vessel.depth()<4,"off-centre rock stops vertical dive",vessel.getY(),vessel.depth());
            level.setBlock(new BlockPos(0,-50,44),Blocks.WATER.defaultBlockState(),18);
            go("underway");
        } else if (phase.equals("underway") && age==140) {
            mark=vessel.position();
            vessel.helm(stranger,2,0,false,false);
        } else if (phase.equals("underway") && age==235) {
            check(vessel.getZ()>mark.z+1 && vessel.speed()>0,"underwater propulsion",vessel.speed(),mark,vessel.position());
            check(DeckPhysics.inDryCompartment(stranger),"seated operator in breathing air");
            vessel.helm(stranger,-1,0,true,false);
            stranger.stopRiding();
            check(vessel.depth()>7.9 && vessel.getY() < -51,"sub reaches ordered depth",vessel.position());
            check(vessel.oxygen()>0 && vessel.oxygen()<1,"oxygen consumption",vessel.oxygen());
            var room=vessel.spec().rooms().get(0);
            Vec3 inside=vessel.pose().toWorld(0,room.y0()+1,(room.z0()+room.z1())/2);
            check(DeckPhysics.inDryPoint(level,inside.x,inside.y,inside.z),"pressure room dry");
            var saved=vessel.saveWithoutId(new net.minecraft.nbt.CompoundTag());
            var restored=NavalRegistry.VESSEL.get().create(level);
            restored.load(saved);
            check(restored.depth()==vessel.depth() && restored.oxygen()==vessel.oxygen() && restored.depthOrder()==8,
                "sub depth, oxygen and order NBT");
            vessel.setDepthOrder(0);
            go("surface");
        } else if (phase.equals("surface") && age==240) {
            check(vessel.depth()==0 && vessel.getY()>-45,"resurfaced",vessel.position());
            vessel.discard();
            VehicleOwnership.get(player.server).remove(vessel.getUUID());
            dev.zeorez.historicalnationsarsenal.naval.PortChecks.run(player,(ok,msg)->check(ok,msg));
            go("port");
        } else if (phase.equals("port") && age==65) {
            player.setGameMode(GameType.CREATIVE);
            player.connection.teleport(0,-43,35,0,0);
            go("done");
            summary();
        }
    }

    static void phase3(ServerPlayer p, ServerLevel level) {
        switch (phase) {
            case "" -> { if (t > 20) setupGunRange(p, level); }
            case "z1_wake" -> z1Wake(p, level);
            case "z1_gun_fwd" -> z1GunFwd(p, level);
            case "z1_gun_aft" -> z1GunAft(p, level);
            case "z1_dock" -> {
                if (age==110) {
                    check(vessel.flag(NavalVessel.DOCKED),"destroyer docked beside portal crane");
                    go("done");
                }
            }
            case "done" -> { if (age == 1) summary(); }
            default -> {}
        }
    }

    static void setupGunRange(ServerPlayer p, ServerLevel level) {
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, level.getServer());
        level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, level.getServer());
        level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, level.getServer());
        level.setDayTime(4000);
        level.setWeatherParameters(6000, 0, false, false);
        for (NavalVessel v : new ArrayList<>(DeckPhysics.vessels(level))) v.discard();
        for (NavalShell s : level.getEntitiesOfClass(NavalShell.class, p.getBoundingBox().inflate(300))) s.discard();
        for (var as : level.getEntitiesOfClass(net.minecraft.world.entity.decoration.ArmorStand.class, new net.minecraft.world.phys.AABB(-120, -64, -120, 120, 40, 200))) as.discard();

        int gx0 = -75, gx1 = 75, gz0 = -85, gz1 = 150;
        BlockState water = Blocks.WATER.defaultBlockState(), stone = Blocks.STONE_BRICKS.defaultBlockState(), air = Blocks.AIR.defaultBlockState();
        BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
        for (int x = gx0 - 1; x <= gx1 + 1; x++) for (int z = gz0 - 1; z <= gz1 + 1; z++) {
            boolean rim = x < gx0 || x > gx1 || z < gz0 || z > gz1;
            for (int y = FLOOR; y <= TOP + 29; y++) {
                b.set(x, y, z);
                BlockState s = y <= TOP ? (rim ? stone : water) : (rim && y == TOP + 1 ? stone : air);
                level.setBlock(b, s, 2 | 16);
            }
        }
        for (int x = -1; x <= 1; x++) level.setBlock(b.set(x, TOP + 1, -34), stone, 2 | 16);
        p.setGameMode(GameType.CREATIVE);
        p.connection.teleport(0.5, TOP + 2, -33.5, 0, 50);
        ItemStack kit = new ItemStack(NavalRegistry.KITS.get("de_z1_1934").get());
        p.setItemInHand(InteractionHand.MAIN_HAND, kit);
        p.setPos(0.5, TOP + 2, -33.5);
        p.setYRot(0); p.setXRot(50);
        var res = kit.getItem().use(level, p, InteractionHand.MAIN_HAND);
        if (DeckPhysics.vessels(level).isEmpty()) {
            log("launch result {} problem {}", res.getResult(),
                    dev.zeorez.historicalnationsarsenal.naval.NavalKitItem.launchProblem(level, HullSpec.get("de_z1_1934"), new Vec3(0.5, TOP + 1, -10.0), 0));
        }
        p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        vessel = DeckPhysics.vessels(level).stream().filter(v -> v.specId().equals("de_z1_1934")).findFirst().orElse(null);
        check(vessel != null, "z1: Type 1934 destroyer launched on water");
        if (vessel == null) { go("done"); return; }
        check(vessel.spec().guns().size() == 7, "z1: 7 gun mounts loaded (5x 12.7 cm + 2x AA)", vessel.spec().guns().size());
        check(Math.abs(vessel.gunBearing(0) - 0f) < .5f && Math.abs(Math.abs(vessel.gunBearing(2)) - 180f) < .5f,
                "z1: bow mounts stow forward (0), stern mounts stow aft (180)", vessel.gunBearing(0), vessel.gunBearing(2));

        stranger = FakePlayerFactory.get(level, new GameProfile(UUID.nameUUIDFromBytes("hna-gun-stranger".getBytes()), "GunStranger"));
        var reg = VehicleOwnership.get(level.getServer());
        reg.entry(vessel.getUUID()).ifPresent(en -> { en.drivers().add(stranger.getUUID()); reg.setDirty(); });
        int helm = vessel.stationsOfKind("helm").get(0);
        Vec3 hat = vessel.stationWorld(vessel.spec().stations().get(helm));
        stranger.setPos(hat.x, hat.y - 1.2, hat.z);
        vessel.useStation(stranger, helm);
        go("z1_wake");
    }

    static void z1Wake(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        if (age == 5) {
            double surf = surface(level, v.getX(), v.getZ());
            check(Math.abs(v.getY() - surf) < .08, "z1: destroyer buoyancy settles at waterline", v.getY(), surf);
            // Place player inside aft turbine room to verify walkable destroyer interior while accelerating
            Vec3 eng = v.pose().fromFrame(0.85, 1.13, -10.0);
            p.getAbilities().flying = false; p.onUpdateAbilities();   // a flying player is deliberately not carried
            p.connection.teleport(eng.x, eng.y, eng.z, v.yawDegrees(), 8);
            for (int i = 0; i < 4; i++) v.helm(stranger, 1, 0, false, false);
        }
        if (age == 75) {
            Vec3 pl = v.pose().toFrame(p.getX(), p.getY(), p.getZ());
            check(Math.abs(pl.x - 0.85) < .45 && pl.z > -12.8 && pl.z < -7.4 && Math.abs(pl.y - 1.1) < .25,
                    "z1: player carried cleanly inside walkable aft turbine room while accelerating", pl);
        }
        if (age>86 && age<134) v.helm(stranger,0,1,false,age==110);
        if (age>=134 && age<165) v.helm(stranger,0,0,false,false);
        if (age == 165) {
            check(Math.abs(v.yawDegrees())>3,"turn at speed",v.yawDegrees());
            check(v.speed() > v.maxSpeed() * .7, "z1: destroyer reaches flank speed", v.speed(), v.maxSpeed());
            for (int i = 0; i < 6 && v.order() != 0; i++) v.helm(stranger, -1, 0, false, false);
            stranger.stopRiding();
        }
        if (age == 210) {
            v.teleportTo(0.5, surface(level, 0.5, 5.5), 5.5);
            v.setHeadingForAdmin(0);
            go("z1_gun_fwd");
        }
    }

    static void z1GunFwd(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        List<Integer> gunStations = v.stationsOfKind("gun");
        int antonStation = gunStations.get(0); // mount 0 (Anton)
        if (age == 2) {
            // Stranger without driver rights must be refused at gun mount
            FakePlayer intruder = FakePlayerFactory.get(level, new GameProfile(UUID.nameUUIDFromBytes("hna-gun-intruder".getBytes()), "Intruder"));
            intruder.setPos(v.stationWorld(v.spec().stations().get(antonStation)).add(0, -1.0, 0));
            v.useStation(intruder, antonStation);
            check(intruder.getVehicle() == null, "gunnery: unauthorised stranger refused at gun mount");

            Vec3 at = v.stationWorld(v.spec().stations().get(antonStation));
            p.connection.teleport(at.x, at.y - 1.0, at.z - .6, 0, 0);
        }
        if (age == 6) {
            v.useStation(p, antonStation);
            check(p.getVehicle() == v && v.gunOf(p) == 0, "gunnery: owner mans Anton 12.7 cm mount (#0)", v.gunOf(p));
        }
        // NavalTestClient looks to bearing +172 deg, elev +45 deg during age 8..78 -> server must clamp to 145 deg, 32 deg!
        if (age == 78) {
            check(v.gunBearing(0) <= 145.1f && v.gunBearing(0) > 135f, "gunnery: forward mount respects firing arc limit (145 deg)", v.gunBearing(0));
            check(Math.abs(v.gunElevation(0) - 32f) < .5f, "gunnery: elevation clamps to mount maximum (32 deg)", v.gunElevation(0));
        }
        // From age 82, NavalTestClient aims at bearing +28 deg, elev +9 deg and clicks attack at age 150
        if (age == 147) {
            check(Math.abs(v.gunBearing(0) - 28f) < 2.5f && Math.abs(v.gunElevation(0) - 9f) < 1.5f,
                    "gunnery: client mouse aim lays turret bearing & elevation smoothly", v.gunBearing(0), v.gunElevation(0));
        }
        if (age == 155) {
            long shells = level.getEntitiesOfClass(NavalShell.class, v.getBoundingBox().inflate(120)).size();
            check(v.gunReloadLeft(0) > 0, "gunnery: left-click fires mount and starts reload timer", v.gunReloadLeft(0));
            check(shells >= 1, "gunnery: ballistic NavalShell spawned in world", shells);
        }
        if (age == 235) {
            p.stopRiding();
            go("z1_gun_aft");
        }
    }

    static void z1GunAft(ServerPlayer p, ServerLevel level) {
        NavalVessel v = vessel;
        List<Integer> gunStations = v.stationsOfKind("gun");
        int caesarStation = gunStations.get(2); // mount 2 (Caesar, stowed at 180, arc [38, 322])
        if (age == 2) {
            // Spawn an unmanned target vessel 34 blocks astern (z = -46) to test stern arc & hull impact damage
            targetVessel = NavalRegistry.VESSEL.get().create(level);
            targetVessel.setPos(0.5, surface(level, 0.5, -46.5), -46.5);
            targetVessel.setup(HullSpec.get("de_harbour_tug"), 90f);
            level.addFreshEntity(targetVessel);

            Vec3 at = v.stationWorld(v.spec().stations().get(caesarStation));
            p.connection.teleport(at.x, at.y - 1.0, at.z + .5, 180, 0);
        }
        if (age == 6) {
            v.useStation(p, caesarStation);
            check(p.getVehicle() == v && v.gunOf(p) == 2, "gunnery: owner mans aft mount Caesar (#2)", v.gunOf(p));
        }
        // NavalTestClient looks to +90 (port) during age 8..50, then -90 (starboard) during age 51..136
        if (age == 50) {
            check(Math.abs(v.gunBearing(2) - 90f) < 2.5f, "gunnery: aft mount lays to port beam (+90)", v.gunBearing(2));
        }
        if (age > 50 && age < 136) {
            if (Math.abs(v.gunBearing(2)) < 35f) check(false, "gunnery: aft turret crossed forward dead zone!", v.gunBearing(2));
        }
        if (age == 136) {
            check(Math.abs(v.gunBearing(2) - (-90f)) < 2.5f, "gunnery: aft mount traversed port -> stern -> starboard without entering dead zone", v.gunBearing(2));
        }
        // NavalTestClient aims dead astern (age 138..180) and fires at age 184 onto targetVessel
        if (age == 225) {
            check(targetVessel != null && targetVessel.health() < targetVessel.spec().health(),
                    "gunnery: shell struck target hull and dealt hull damage",
                    targetVessel == null ? -1 : targetVessel.health(), targetVessel == null ? -1 : targetVessel.spec().health());
            p.stopRiding();
            for(int x=-12;x<=-3;x++) for(int z=-20;z<=33;z++)
                for(int y=TOP;y<=TOP+1;y++)
                    level.setBlock(new BlockPos(x,y,z),Blocks.STONE_BRICKS.defaultBlockState(),18);
            var crane=new BlockPos(-7,TOP+2,6);
            level.setBlock(crane,NavalRegistry.CRANE.get().defaultBlockState().setValue(
                net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING,net.minecraft.core.Direction.EAST),18);
            level.blockEvent(crane,NavalRegistry.CRANE.get(),1,0);
            p.connection.teleport(-3.5,TOP+2,4,270,0);
            v.teleportTo(.5,surface(level,.5,4),4);
            v.setHeadingForAdmin(0);
            targetVessel.teleportTo(-15.5,surface(level,-15.5,2),2);
            targetVessel.setHeadingForAdmin(0);
            go("z1_dock");
        }
    }
}
