package dev.zeorez.historicalnationsarsenal.navaltest;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnationsarsenal.naval.DeckPhysics;
import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.level.BlockEvent;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;

/**
 * Phase 5: every hull named in -Dhna.fleet is launched, boarded, driven through a turn with a real client player and an armour stand
 * standing on it, every gun mount is manned, laid and fired, submarines dive and surface, icebreakers open (and are refused) sea ice.
 */
final class FleetTrial {
    static final List<String> IDS = Arrays.stream(System.getProperty("hna.fleet", "").split(",")).filter(s -> !s.isBlank()).toList();
    static final int SEA = -45;
    static int index = -1;
    static final List<FakePlayer> gunners = new ArrayList<>();
    static FakePlayer captain;
    static ArmorStand rider;
    static Vec3 start, playerAt, riderAt;
    static float startYaw;
    static double[] aim;
    static double worstPlayer, worstRider, top;
    static int broken, refused;
    static double protectFrom = Double.MAX_VALUE;
    static long nanos; static int nanoTicks;

    static HullSpec.Station first(HullSpec s, String... kinds) {
        for (String k : kinds) for (var q : s.stations()) if (q.kind().equals(k)) return q;
        return null;
    }
    static FakePlayer hand(ServerLevel l, String name) { return FakePlayerFactory.get(l, new GameProfile(UUID.nameUUIDFromBytes(("hna-" + name).getBytes()), name)); }
    static void fill(ServerLevel l, int x0, int x1, int z0, int z1, int y, Block b) {
        var p = new BlockPos.MutableBlockPos();
        for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) l.setBlock(p.set(x, y, z), b.defaultBlockState(), 18);
    }
    static void iceBreak(BlockEvent.BreakEvent e) {
        if (e.getPos().getZ() >= protectFrom) { e.setCanceled(true); refused++; } else broken++;
    }

    static NavalVessel launch(ServerPlayer p, ServerLevel l, HullSpec s, double z) {
        NavalVessel v = NavalRegistry.VESSEL.get().create(l);
        v.setPos(.5, SEA + .89, z);
        v.setup(s, 0);
        l.addFreshEntity(v);
        var reg = VehicleOwnership.get(p.server);
        reg.registerPlaced(v.getUUID(), p.getUUID(), s.id() + "_kit", l.getGameTime());
        reg.entry(v.getUUID()).ifPresent(en -> { en.drivers().add(captain.getUUID()); for (var g : gunners) en.drivers().add(g.getUUID()); });
        v.setFuelForAdmin((float) s.fuelCapacity());
        return v;
    }
    static void station(NavalVessel v, FakePlayer who, int i) {
        who.setPos(v.stationWorld(v.spec().stations().get(i)).add(0, -1, 0));
        v.useStation(who, i);
    }
    static void clear(ServerPlayer p, ServerLevel l) {
        captain.stopRiding();
        for (var g : gunners) g.stopRiding();
        if (rider != null) rider.discard();
        for (var v : new ArrayList<>(DeckPhysics.vessels(l))) { VehicleOwnership.get(p.server).remove(v.getUUID()); v.discard(); }
    }

    static void server(ServerPlayer p, ServerLevel l) {
        int age = NavalTest.age;
        var v = NavalTest.vessel;
        if (NavalTest.t < 35) return;
        String ph = NavalTest.phase;
        if (ph.isEmpty()) {
            captain = hand(l, "FleetCaptain");
            for (int i = 0; i < 20; i++) gunners.add(hand(l, "Gunner" + i));
            p.setGameMode(GameType.CREATIVE);
            p.connection.teleport(40, SEA + 2, 0, 0, 0);
            for (var r : List.of(GameRules.RULE_DAYLIGHT, GameRules.RULE_WEATHER_CYCLE, GameRules.RULE_DOMOBSPAWNING)) l.getGameRules().getRule(r).set(false, p.server);
            l.setDayTime(3200);
            l.setWeatherParameters(100000, 0, false, false);
            for (int y = -59; y <= SEA; y++) fill(l, -63, 63, -55, 127, y, y == -59 ? Blocks.STONE_BRICKS : Blocks.WATER);
            for (int y = -58; y <= SEA + 1; y++) { fill(l, -63, 63, -55, -55, y, Blocks.STONE_BRICKS); fill(l, -63, 63, 127, 127, y, Blocks.STONE_BRICKS); fill(l, -63, -63, -55, 127, y, Blocks.STONE_BRICKS); fill(l, 63, 63, -55, 127, y, Blocks.STONE_BRICKS); }
            MinecraftForge.EVENT_BUS.addListener(FleetTrial::iceBreak);
            NavalTest.go("ready");
            return;
        }
        if (ph.equals("ready") ? age > 110 : ph.equals("next")) {
            if (++index >= IDS.size()) { NavalTest.go("done"); NavalTest.summary(); return; }
            clear(p, l);
            HullSpec s = HullSpec.get(IDS.get(index));
            v = NavalTest.vessel = launch(p, l, s, -5);
            // standing places: a passenger on the open deck by the ladder, the player at the hold or bunker post
            var deck = first(s, "ladder"); var post = first(s, "cargohand", "engineer", "ladder");
            Vec3 d = v.pose().toWorld(deck.tx(), deck.ty(), deck.tz()), w = v.pose().toWorld(post.tx(), post.ty(), post.tz());
            rider = new ArmorStand(l, d.x, d.y + .1, d.z);
            l.addFreshEntity(rider);
            p.getAbilities().flying = false; p.onUpdateAbilities();
            p.connection.teleport(w.x, w.y + .1, w.z, 0, 0);
            NavalTest.go("fleet_" + s.id());
            return;
        }
        if (ph.startsWith("fleet_")) drive(p, l, v, age);
        else if (ph.startsWith("dive_")) dive(p, l, v, age);
        else if (ph.startsWith("ice_")) ice(p, l, v, age);
        else if (ph.equals("done") && age == 60) p.server.halt(false);
    }

    static void drive(ServerPlayer p, ServerLevel l, NavalVessel v, int age) {
        HullSpec s = v.spec();
        String id = s.id() + ": ";
        if (age == 24) {
            NavalTest.check(Math.abs(v.getY() - (SEA + .89)) < .12, id + "floats at its waterline", v.getY());
            station(v, captain, v.stationsOfKind("helm").get(0));
            NavalTest.check(captain.getVehicle() == v && v.seatKind(captain).equals("helm"), id + "helm boarding");
            var mounts = v.stationsOfKind("gun");
            aim = new double[s.guns().size()];
            int manned = 0;
            for (int i = 0; i < mounts.size(); i++) {
                station(v, gunners.get(i), mounts.get(i));
                int g = v.gunOf(gunners.get(i));
                if (g < 0) continue;
                manned++;
                var gun = s.guns().get(g);
                double best = gun.stow();
                for (double b : new double[]{90, -90, 60, -60, 120, -120, 180, 0}) if (gun.inArc(b) && !gun.masked(b)) { best = b; break; }
                aim[g] = best;
            }
            NavalTest.check(manned == s.guns().size(), id + "every gun mount can be manned", manned, s.guns().size());
            for (int i = 0; i < 4; i++) v.helm(captain, 1, 0, false, false);
            start = v.position(); startYaw = v.yawDegrees();
            riderAt = local(v, rider.position());
            worstRider = top = 0;
        }
        if (age <= 24) return;
        if (age < 170) {
            v.helm(captain, 0, age > 80 && age < 150 ? 1 : 0, false, age == 60);
            for (var g : gunners) { int i = v.gunOf(g); if (i >= 0) v.layGun(g, (float) aim[i], 8); }
            Vec3 b = local(v, rider.position());
            worstRider = Math.max(worstRider, b.distanceTo(riderAt));
            top = Math.max(top, v.speed());
        }
        if (age == 152 && !s.guns().isEmpty()) {
            long before = l.getEntitiesOfClass(dev.zeorez.historicalnationsarsenal.naval.NavalShell.class, v.getBoundingBox().inflate(150)).size();
            for (var g : gunners) if (v.gunOf(g) >= 0) v.fireGun(g);
            int fired = 0, barrels = 0; StringBuilder silent = new StringBuilder();
            for (int i = 0; i < s.guns().size(); i++) { barrels += s.guns().get(i).barrels(); if (v.gunReloadLeft(i) > 0) fired++; else silent.append(i).append('@').append(v.gunBearing(i)).append(' '); }
            long shells = l.getEntitiesOfClass(dev.zeorez.historicalnationsarsenal.naval.NavalShell.class, v.getBoundingBox().inflate(150)).size() - before;
            NavalTest.check(fired == s.guns().size() && shells >= barrels, id + "all mounts fire", fired, s.guns().size(), "shells", shells, barrels, silent);
        }
        if (age == 172) {
            double want = Math.min(v.maxSpeed() * .85, s.accel() * 146 * .45);
            NavalTest.check(top > want && v.position().distanceTo(start) > 4, id + "gets under way", top, "wanted", want, "max", v.maxSpeed(), v.position().distanceTo(start));
            float turned = Math.abs(net.minecraft.util.Mth.wrapDegrees(v.yawDegrees() - startYaw));
            NavalTest.check(turned > 1.5, id + "answers the rudder", turned);
            NavalTest.check(worstRider < .5, id + "passenger entity stays put", worstRider);
            NavalTest.check(dryPost(l, v), id + "crew posts below the waterline are dry");
            NavalTest.check(v.health() >= s.health() * .98, id + "undamaged by its own guns", v.health(), s.health());
            NavalTest.check(v.fuel() < s.fuelCapacity(), id + "burns fuel", v.fuel(), s.fuelCapacity());
            var tag = v.saveWithoutId(new CompoundTag());
            var back = NavalRegistry.VESSEL.get().create(l); back.load(tag);
            NavalTest.check(back.specId().equals(s.id()) && back.fuel() == v.fuel() && back.yawDegrees() == v.yawDegrees(), id + "save and load");
        }
        if (age == 222) {
            NavalTest.log("tick {} ms {}", s.id(), String.format("%.2f", p.server.getAverageTickTime()));
            if (s.submarine()) {
                for (int i = 0; i < 6; i++) v.helm(captain, -1, 0, false, false);
                for (var g : gunners) g.stopRiding();
                v.teleportTo(.5, SEA + .89, 20); v.setHeadingForAdmin(0);
                rider.discard();
                NavalTest.go("dive_" + s.id());
            } else if (s.icebreaker() > 0) iceSetup(p, l, s);
            else NavalTest.go("next");
        }
    }

    /** Every crew post under the waterline lies in a compartment without water. */
    static boolean dryPost(ServerLevel l, NavalVessel v) {
        for (var q : v.spec().stations()) if (q.kind().equals("engineer") || q.kind().equals("cargohand")) {
            Vec3 at = v.pose().toWorld(q.tx(), q.ty() + .5, q.tz());
            if (q.ty() + .5 < 0 && !DeckPhysics.inDryPoint(l, at.x, at.y, at.z)) return false;
        }
        return true;
    }
    static Vec3 local(NavalVessel v, Vec3 at) { return v.pose().toLocal(at.x, at.y, at.z); }

    static void dive(ServerPlayer p, ServerLevel l, NavalVessel v, int age) {
        String id = v.specId() + ": ";
        if (age == 5) v.setDepthOrder(7);
        if (age == 150) {
            NavalTest.check(v.depth() > 5.5, id + "dives to the ordered depth", v.depth(), v.depthOrder());
            NavalTest.check(DeckPhysics.inDryCompartment(captain), id + "crew breathes in the pressure hull");
            var r = v.spec().rooms().get(0);
            Vec3 in = v.pose().toWorld((r.x0() + r.x1()) / 2, r.y0() + 1, (r.z0() + r.z1()) / 2);
            NavalTest.check(DeckPhysics.inDryPoint(l, in.x, in.y, in.z), id + "compartment dry under water");
            NavalTest.check(v.oxygen() < 1 && v.oxygen() > 0, id + "uses oxygen", v.oxygen());
            start = v.position();
            v.helm(captain, 1, 0, false, false); v.helm(captain, 1, 0, false, false);
        }
        if (age > 150 && age < 205) v.helm(captain, 0, 0, false, false);
        if (age == 205) {
            NavalTest.check(v.position().distanceTo(start) > .4 && v.depth() > 5.5, id + "moves submerged", v.position().distanceTo(start));
            var tag = v.saveWithoutId(new CompoundTag());
            var back = NavalRegistry.VESSEL.get().create(l); back.load(tag);
            NavalTest.check(back.depth() == v.depth() && back.oxygen() == v.oxygen(), id + "underwater state saved");
            v.setDepthOrder(0);
        }
        if (age == 380) { NavalTest.check(v.depth() < .3 && v.getY() > SEA + .6, id + "surfaces", v.depth(), v.getY()); NavalTest.go("next"); }
    }

    // ice sheet from ICE0: natural ice, then a band this ship may not touch (protected land stand-in: cancelled break event)
    static final int ICE0 = 30, SAFE = 44;
    static void iceSetup(ServerPlayer p, ServerLevel l, HullSpec s) {
        clear(p, l);
        fill(l, -30, 30, ICE0, 70, SEA, s.icebreaker() > 1 ? Blocks.PACKED_ICE : Blocks.ICE);
        fill(l, -30, 30, ICE0, 70, SEA - 1, Blocks.ICE);
        fill(l, -3, 3, 70, 74, SEA, Blocks.STONE);
        broken = refused = 0; protectFrom = SAFE;
        NavalTest.vessel = launch(p, l, s, ICE0 - s.length() / 2 - 3);
        p.connection.teleport(20.5, SEA + 1.1, ICE0 + 8.5, 90, 10);
        station(NavalTest.vessel, captain, NavalTest.vessel.stationsOfKind("helm").get(0));
        NavalTest.go("ice_" + s.id());
    }
    static int intact(ServerLevel l, int z0, int z1, int x0, int x1) {
        int n = 0;
        for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) if (!l.getFluidState(new BlockPos(x, SEA, z)).isEmpty()) n++;
        return n;
    }
    static void ice(ServerPlayer p, ServerLevel l, NavalVessel v, int age) {
        String id = v.specId() + ": ";
        HullSpec s = v.spec();
        boolean breaker = s.icebreaker() > 0;
        if (age == 3) for (int i = 0; i < 4; i++) v.helm(captain, 1, 0, false, false);
        if (breaker && age == 420) {
            double bow = v.getZ() + s.length() / 2;
            NavalTest.check(bow > ICE0 + 8 && broken > 40, id + "opens a channel through sea ice", bow, broken);
            NavalTest.check(bow < SAFE + 1.2 && refused > 0 && intact(l, SAFE, 69, -30, 30) == 0, id + "protected ice is refused and stops the ship", bow, refused);
            NavalTest.check(intact(l, ICE0, 69, -30, -9) + intact(l, ICE0, 69, 9, 30) == 0, id + "ice beside the channel untouched");
            // an ordinary destroyer meets the same sheet
            clear(p, l); protectFrom = Double.MAX_VALUE; broken = 0;
            fill(l, -30, 30, ICE0, 70, SEA, Blocks.ICE);
            var d = HullSpec.get("su_gnevny");
            NavalTest.vessel = launch(p, l, d, ICE0 - d.length() / 2 - 4);
            station(NavalTest.vessel, captain, NavalTest.vessel.stationsOfKind("helm").get(0));
            NavalTest.go("ice_ordinary_" + s.id());
        }
        if (!breaker && age == 130) {
            double bow = v.getZ() + s.length() / 2;
            NavalTest.check(bow < ICE0 + 1.5 && broken == 0 && intact(l, ICE0, 69, -30, 30) == 0, id + "ordinary ship is held by ice and breaks none", bow, broken);
            NavalTest.check(v.health() >= s.health() * .9, id + "ice contact does not wreck the ship", v.health(), s.health());
            fill(l, -30, 30, ICE0, 74, SEA, Blocks.WATER); fill(l, -30, 30, ICE0, 70, SEA - 1, Blocks.WATER);
            NavalTest.go("next");
        }
    }

    static void client(Minecraft mc, NavalVessel v, String ph, int age) {
        if (ph.equals("done")) { GameplayCapture.close(); return; }
        if (v == null || v.spec() == null) return;
        HullSpec s = v.spec();
        if ("1".equals(System.getenv("HNA_CAPTURE")) && !ph.equals("next")) GameplayCapture.frame(mc, ph, age);
        double L = s.length(), k = Math.max(1, L * .051);
        mc.options.hideGui = true;
        mc.player.setInvisible(ph.startsWith("fleet_") && age > 170);
        if (ph.startsWith("fleet_")) {
            // the client simulates its own player: it must neither slide, sink nor be left behind while the ship moves and turns
            Vec3 me = local(v, mc.player.position());
            if (age == 26) { playerAt = me; worstPlayer = 0; }
            if (age > 26 && age < 170) worstPlayer = Math.max(worstPlayer, me.distanceTo(playerAt));
            if (age == 170) {
                NavalTest.check(worstPlayer < .45, s.id() + ": player stays put on the moving deck", worstPlayer, playerAt, me);
                NavalTest.check(!mc.player.isInWater(), s.id() + ": player stays dry");
            }
            var eng = first(s, "engineer", "cargohand", "ladder"); var helm = first(s, "helm"); var hold = first(s, "cargohand", "engineer", "ladder");
            if (age < 20) { NavalTestClient.look(mc, v, L * .43 + 2, L * .19 + 2, L * .38 + 2, 0, Math.max(1.7, k), L * .095); snap(age, 17, ph); }
            else if (age < 150) { NavalTestClient.look(mc, v, -L * .42 - 3, L * .24 + 3, -L * .62 - 3, 0, 1, -L * .05); snap(age, 148, "wake_" + s.id()); }
            else if (age < 172) { NavalTestClient.look(mc, v, L * .5 + 3, L * .16 + 3, L * .45 + 3, 0, 2, 0); if (!s.guns().isEmpty()) { snap(age, 155, "fire1_" + s.id()); snap(age, 166, "fire2_" + s.id()); } }
            else if (age < 186) { NavalTestClient.look(mc, v, helm.x(), helm.y() + .75, helm.z() - 1.1, helm.x(), helm.y() + .45, helm.z() + 4); snap(age, 184, "in1_" + s.id()); }
            else if (age < 199) { inside(mc, v, eng, 1); snap(age, 197, "in2_" + s.id()); }
            else { inside(mc, v, hold, -1); snap(age, 211, "in3_" + s.id()); }
        } else if (ph.startsWith("dive_")) {
            if (age < 180) { NavalTestClient.look(mc, v, L * .3 + 3, 3, L * .3 + 3, 0, 1, 0); snap(age, 176, ph); }
            else { var r = s.rooms().get(0); NavalTestClient.look(mc, v, (r.x0() + r.x1()) / 2, r.y0() + 1.55, r.z0() + .4, (r.x0() + r.x1()) / 2, r.y0() + 1.2, r.z1()); snap(age, 195, "divein_" + s.id()); }
        } else if (ph.startsWith("ice_")) {
            NavalTestClient.look(mc, v, L * .35 + 4, L * .22 + 4, L * .62 + 4, 0, 1, L * .3);
            snap(age, s.icebreaker() > 0 ? 300 : 110, ph);
        }
        if (age == 100) NavalTest.log("frame {} fps {} heapMiB {}", ph, mc.getFps(), (Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory()) / 1048576);
    }
    static final java.util.Set<String> taken = new java.util.HashSet<>();
    static void snap(int age, int at, String name) { if (age >= at && taken.add(name)) NavalTestClient.shot(name); }
    /** Eye level at a crew post, looking down the longest free line between the bulkheads. */
    static void inside(Minecraft mc, NavalVessel v, HullSpec.Station q, int dir) {
        double ex = q.tx(), ey = q.ty() + 1.55, ez = q.tz(), best = 0, bx = 0, bz = 1;
        for (int k = 0; k < 24; k++) {
            double dx = Math.sin(k * Math.PI / 12), dz = Math.cos(k * Math.PI / 12), far = 0;
            free: for (; far < 14; far += .15) for (var b : v.spec().solids()) if (b.contains(ex + dx * far, ey - .1 - far * .03, ez + dz * far)) break free;
            if (far > best) { best = far; bx = dx; bz = dz; }
        }
        double back = 0;
        back: for (; back < 1.6; back += .1) for (var b : v.spec().solids()) if (b.contains(ex - bx * (back + .3), ey, ez - bz * (back + .3))) break back;
        NavalTestClient.look(mc, v, ex - bx * back, ey, ez - bz * back, ex + bx * 4, ey - .45, ez + bz * 4);
    }
}
