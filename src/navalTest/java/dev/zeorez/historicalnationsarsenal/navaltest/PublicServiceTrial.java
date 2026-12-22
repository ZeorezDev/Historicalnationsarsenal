package dev.zeorez.historicalnationsarsenal.navaltest;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnations.api.EconomyApi;
import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnations.integration.TownTerritories;
import dev.zeorez.historicalnations.population.PopulationData;
import dev.zeorez.historicalnationsarsenal.crew.*;
import dev.zeorez.historicalnationsarsenal.naval.*;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.*;

import static dev.zeorez.historicalnationsarsenal.navaltest.NavalTest.*;

/**
 * Multi-town & multi-nation QA trial:
 * - Cross-nation OPaC + HNC parcel storage & route permission refusal
 * - Real connected ServerPlayer (Town A / Nation A) buying tickets on Town B's municipal ferry, private MTS bus, and Nation B's state aircraft
 * - Insufficient funds rejection & free municipal transit (fare = 0)
 * - TankSpecs military crew roles on Tiger I (driver, gunner, commander, loader)
 * - Manual player-helm trawler net cycle & warm/cold biome catch filtering
 * - HNC Political World Map route planning layer (mapselect, mapmark, unloaded guard) & live map screenshot
 */
final class PublicServiceTrial {
    static UUID townA = UUID.randomUUID(), townB = UUID.randomUUID();
    static UUID nationA, nationB;
    static FakePlayer mayorB;
    static Entity stPlane;
    static NavalVessel ferry, trawler;
    static Vehicle bus, plane, tiger;
    static Fleet.Trip ferryTrip, busTrip, airTrip, trawlTrip;
    static boolean mapOpened, mapShot;

    static void fundPlayer(net.minecraft.server.MinecraftServer s, UUID playerId, String cur, long balance) throws Exception {
        var w = WorldRegistry.get(s);
        var ledgerField = WorldRegistry.class.getDeclaredField("ledger");
        ledgerField.setAccessible(true);
        Object ledger = ledgerField.get(w);
        var accClass = Class.forName("dev.zeorez.historicalnations.core.Ledger$Account");
        var playerMethod = accClass.getDeclaredMethod("player", UUID.class);
        playerMethod.setAccessible(true);
        var inMethod = accClass.getDeclaredMethod("in", String.class);
        inMethod.setAccessible(true);
        Object acc = inMethod.invoke(playerMethod.invoke(null, playerId), cur);
        var stateMethod = ledger.getClass().getDeclaredMethod("state", accClass);
        stateMethod.setAccessible(true);
        Object st = stateMethod.invoke(ledger, acc);
        var balField = st.getClass().getDeclaredField("balance");
        balField.setAccessible(true);
        balField.setLong(st, balance);
    }

    static net.minecraft.world.entity.Mob seedForOwner(ServerLevel l, UUID employerId, UUID townId, Entity nearEntity, Fleet fleet, Fleet.Trip tr, int seat) throws Exception {
        var type = ForgeRegistries.ENTITY_TYPES.getKeys().stream()
                .filter(k -> k.getNamespace().equals("workers") && k.getPath().contains("fisher")).findFirst().orElseThrow();
        var worker = (net.minecraft.world.entity.Mob) ForgeRegistries.ENTITY_TYPES.getValue(type).create(l);
        // Workers 1.x workers are TamableAnimals; Workers 2.x workers are Recruits mobs with their own owner fields.
        if (worker instanceof TamableAnimal tame) { tame.setTame(true); tame.setOwnerUUID(employerId); }
        else {
            worker.getClass().getMethod("setOwnerUUID", java.util.Optional.class).invoke(worker, java.util.Optional.of(employerId));
            worker.getClass().getMethod("setIsOwned", boolean.class).invoke(worker, true);
        }
        worker.setPos(nearEntity.getX() + .65, nearEntity.getY() + 1, nearEntity.getZ());
        UUID cid = UUID.randomUUID();
        worker.getPersistentData().putUUID("HncCitizen", cid);
        var row = new CompoundTag();
        row.putUUID("Id", cid);
        row.putUUID("Town", townId);
        row.putUUID("Entity", worker.getUUID());
        row.putString("State", "LOADED");
        row.putString("Role", "WORKER");
        row.putString("Name", "Pilot " + seat);
        var job = new CompoundTag();
        job.putUUID("Id", UUID.randomUUID());
        job.putUUID("Employer", employerId);
        job.putUUID("Parcel", UUID.randomUUID());
        job.putString("Profession", type.toString());
        row.put("Employment", job);
        var person = Class.forName(PopulationData.class.getName() + "$Citizen");
        var read = person.getDeclaredMethod("read", CompoundTag.class);
        read.setAccessible(true);
        var add = PopulationData.class.getDeclaredMethod("add", person);
        add.setAccessible(true);
        add.invoke(PopulationData.get(l.getServer()), read.invoke(null, row));
        l.addFreshEntity(worker);
        fleet.assign(tr, new Fleet.Member(cid, worker.getUUID(), "Pilot " + seat, seat));
        return worker;
    }

    static void consoleProcess(ServerPlayer actor, long tickSalt, Console.Input input) throws Exception {
        actor.getPersistentData().putLong("HnaCrewPacket", -tickSalt);
        var m = Console.class.getDeclaredMethod("process", ServerPlayer.class, Console.Input.class);
        m.setAccessible(true);
        m.invoke(null, actor, input);
    }

    static void server(ServerPlayer playerA, ServerLevel l, int tick) throws Exception {
        if (tick == 30) {
            playerA.setGameMode(net.minecraft.world.level.GameType.CREATIVE);
            playerA.getAbilities().flying = true;
            playerA.onUpdateAbilities();
            l.setDayTime(2000);
            for (int x = -22; x <= 20; x++) for (int z = -12; z <= 48; z++) {
                if (x >= -4 && x <= 18) {
                    for (int y = 50; y < 60; y++)
                        l.setBlock(new BlockPos(x, y, z), (y == 50 || x == 18 || z == -12 || z == 48 ? Blocks.STONE : Blocks.WATER).defaultBlockState(), 18);
                } else {
                    l.setBlock(new BlockPos(x, 59, z), Blocks.STONE.defaultBlockState(), 18);
                }
            }
            for (int z = -4; z <= 6; z++) l.setBlock(new BlockPos(-4, 60, z), Blocks.STONE_BRICKS.defaultBlockState(), 3);
            l.setBlock(new BlockPos(-4, 60, 0), Blocks.BARREL.defaultBlockState(), 3);
            // Spawn Fi 156 at tick 30 so it settles onto the runway (onGround == true) before tick 95!
            stPlane = ForgeRegistries.ENTITY_TYPES.getValue(ResourceLocation.parse("hna_aviation:"+TransportTrial.PLANE)).create(l);
            stPlane.moveTo(-14.5, 60.05, 16.5, 0, TransportTrial.SMALL ? -10.6f : 0);
            l.addFreshEntity(stPlane);
            playerA.connection.teleport(-6, 61, 2, 0, 10);
        }

        if (tick == 95) {
            var s = playerA.server;
            var w = WorldRegistry.get(s);
            var claim = TownTerritories.class.getDeclaredMethod("claimInOpac", ServerPlayer.class, UUID.class, Territory.Location.class);
            claim.setAccessible(true);
            var ctor = Geography.Founding.class.getDeclaredConstructor(int.class, String.class);
            ctor.setAccessible(true);

            // Town A (Hamburg / Hanse) led by real connected ServerPlayer playerA
            var locA = new Territory.Location(l.dimension().location(), -1, 0);
            int idxA = (int) claim.invoke(new TownTerritories(s), playerA, townA, locA);
            w.createTownWithTerritory(townA, playerA.getUUID(), ctor.newInstance(21, "Hamburg"), locA, new Territory(townA, playerA.getUUID(), idxA));
            nationA = w.createNation(playerA.getUUID(), "Hanse").id();

            // Town B (Bremen / Weser) led by mayorB (operator of foreign municipal ferry, private bus, and state aircraft)
            UUID mayorBId = UUID.randomUUID();
            mayorB = new FakePlayer(l, new GameProfile(mayorBId, "MayorB"));
            mayorB.setPos(52, 61, 52);
            var locB = new Territory.Location(l.dimension().location(), 3, 3);
            int idxB = (int) claim.invoke(new TownTerritories(s), mayorB, townB, locB);
            w.createTownWithTerritory(townB, mayorBId, ctor.newInstance(22, "Bremen"), locB, new Territory(townB, mayorBId, idxB));
            nationB = w.createNation(mayorBId, "Weser").id();

            String cur = w.officialTownCurrency(townB);
            fundPlayer(s, playerA.getUUID(), cur, 100L);
            fundPlayer(s, mayorBId, cur, 0L);

            // 1. Cross-nation OPaC + HNC parcel storage permission check
            var permitsMethod = Class.forName("dev.zeorez.historicalnationsarsenal.crew.Personnel")
                    .getDeclaredMethod("permits", ServerLevel.class, BlockPos.class, UUID.class, boolean.class);
            permitsMethod.setAccessible(true);
            boolean mayorAllowed = (boolean) permitsMethod.invoke(null, l, new BlockPos(-4, 60, 0), playerA.getUUID(), true);
            boolean foreignerAllowed = (boolean) permitsMethod.invoke(null, l, new BlockPos(-4, 60, 0), mayorBId, true);
            check(mayorAllowed && !foreignerAllowed, "cross-nation parcel storage permission enforced", mayorAllowed, foreignerAllowed);

            // 2. Town B's Municipal Ferry (MUNICIPAL -> townB, managed by mayorB, fare = 15)
            ferry = NavalRegistry.VESSEL.get().create(l);
            ferry.setup(HullSpec.get(NavalTest.hull("de_ferry")), 0);
            ferry.setPos(1.5, 59.89, 1.0);
            l.addFreshEntity(ferry);
            vessel = ferry;
            VehicleOwnership.get(s).registerPlaced(ferry.getUUID(), mayorBId, "naval:de_ferry", l.getGameTime());
            VehicleOwnership.get(s).put(ferry.getUUID(),
                    VehicleOwnership.get(s).entry(ferry.getUUID()).get().withOwner(VehicleOwnership.Kind.MUNICIPAL, townB));

            var fleet = Fleet.get(s);
            ferryTrip = new Fleet.Trip();
            ferryTrip.actor = mayorBId;
            ferryTrip.vehicle = ferryTrip.body = ferry.getUUID();
            ferryTrip.dim = l.dimension().location().toString();
            ferryTrip.name = "Bremen Ferry";
            ferryTrip.fare = 15;
            ferryTrip.stops.add(new Fleet.Stop(new BlockPos(1, 60, 1), null, Fleet.Policy.PASS));
            ferryTrip.stops.add(new Fleet.Stop(new BlockPos(1, 60, 28), null, Fleet.Policy.PASS));
            fleet.trips.put(ferry.getUUID(), ferryTrip);

            // Real playerA (citizen of Town A / Nation A) tries to alter Town B's ferry route -> must be denied!
            playerA.connection.teleport(0.5, 61.0, 1.0, 0, 10);
            consoleProcess(playerA, 101, new Console.Input("rename", ferry.getUUID(), 0, "Hijack"));
            consoleProcess(playerA, 102, new Console.Input("undo", ferry.getUUID(), 0, ""));
            check(ferryTrip.name.equals("Bremen Ferry") && ferryTrip.stops.size() == 2,
                    "foreign player blocked from route management", ferryTrip.name, ferryTrip.stops.size());

            // Real playerA buys 15-unit ticket on Town B's municipal ferry through Console 'buy' packet path!
            check(Fares.offer(ferry.getUUID(), playerA), "ferry ticket offered on unpaid interaction");
            check(!Fares.buy(Vehicle.Adapters.find(ferry), playerA, 5), "mismatched quoted fare rejected");
            consoleProcess(playerA, 103, new Console.Input("buy", ferry.getUUID(), 15, ""));
            long walletAfterFerry = w.playerWalletBalance(playerA.getUUID(), cur);
            long townBAfterFerry = EconomyApi.get(s).getTownBalance(townB, cur);
            check(playerA.getVehicle() == ferry && ferry.seatKind(playerA).startsWith("seat")
                    && walletAfterFerry == 85L && townBAfterFerry == 15L && ferryTrip.ledger.size() == 1,
                    "cross-town municipal ferry ticket and treasury credit", playerA.getVehicle() == ferry, walletAfterFerry, townBAfterFerry, ferryTrip.ledger);
            playerA.stopRiding();

            // 3. Locate placed MTS Bus & Tiger I tank
            for (Entity e : l.getAllEntities()) {
                Vehicle v = Vehicle.Adapters.find(e);
                if (v == null || v.aircraft() || e instanceof NavalVessel) continue;
                if (v.roles().size() > 10) bus = v;
                else if (v.roles().contains("commander")) tiger = v;
            }
            check(tiger != null && tiger.roles().containsAll(List.of("driver", "gunner", "commander", "loader")),
                    "Tiger I exposes distinct military crew roles", tiger == null ? "missing" : tiger.roles());

            check(bus != null && bus.hasPassengers(), "Opel Blitz Bus detected with passenger seats");
            if (bus != null) {
                // Transfer bus ownership to mayorB (PRIVATE -> mayorBId, fare = 10) so real playerA buys a private bus ticket!
                VehicleOwnership.get(s).registerPlaced(bus.id(), mayorBId, "hna_de:de_opel_blitz_bus", l.getGameTime());
                VehicleOwnership.get(s).put(bus.id(),
                        VehicleOwnership.get(s).entry(bus.id()).get().withOwner(VehicleOwnership.Kind.PRIVATE, mayorBId));
                busTrip = new Fleet.Trip();
                busTrip.actor = mayorBId;
                busTrip.vehicle = bus.id();
                busTrip.body = bus.body().getUUID();
                busTrip.dim = l.dimension().location().toString();
                busTrip.name = "Line 4 Bus";
                busTrip.fare = 10;
                fleet.trips.put(bus.id(), busTrip);
                playerA.connection.teleport(bus.body().getX() + 1.5, bus.body().getY() + 0.2, bus.body().getZ(), 0, 10);
                check(Fares.offer(bus.id(), playerA), "bus ticket offered on unpaid interaction");
                log("BUS pre-buy pos {} playerPos {} within {} speed {} occ {} owner {}",
                        bus.body().position(), playerA.position(), bus.within(playerA.position(), 10), bus.speed(), bus.occupants(),
                        VehicleOwnership.get(s).entry(bus.id()));
                consoleProcess(playerA, 104, new Console.Input("buy", bus.id(), 10, ""));
                long walletAfterBus = w.playerWalletBalance(playerA.getUUID(), cur);
                long mayorBWallet = w.playerWalletBalance(mayorBId, cur);
                check(playerA.isPassenger() && bus.occupants() == 1
                        && walletAfterBus == 75L && mayorBWallet == 10L && busTrip.ledger.size() == 1,
                        "paid MTS bus passenger ticket and seating", playerA.isPassenger(), walletAfterBus, mayorBWallet, busTrip.ledger);
                bus.ejectPassenger(playerA);
            }

            // 4. Paid State Civilian Aircraft (de_fi156, STATE -> nationB, fare = 20) with NPC pilot in seat 0
            plane = Vehicle.Adapters.find(stPlane);
            VehicleOwnership.get(s).registerPlaced(plane.id(), mayorBId, TransportTrial.PLANE, l.getGameTime());
            VehicleOwnership.get(s).put(plane.id(),
                    VehicleOwnership.get(s).entry(plane.id()).get().withOwner(VehicleOwnership.Kind.STATE, nationB));
            airTrip = new Fleet.Trip();
            airTrip.actor = mayorBId;
            airTrip.vehicle = airTrip.body = plane.id();
            airTrip.dim = l.dimension().location().toString();
            airTrip.name = "Lufthansa 1";
            airTrip.fare = 20;
            fleet.trips.put(plane.id(), airTrip);
            var pilotMob = seedForOwner(l, mayorBId, townB, stPlane, fleet, airTrip, 0);
            check(plane.mount(pilotMob, 0), "NPC pilot seated in aircraft cockpit", stPlane.onGround(), stPlane.getPassengers().size());

            playerA.connection.teleport(stPlane.getX() + 1.5, stPlane.getY(), stPlane.getZ(), 0, 10);
            var airOwner = VehicleOwnership.get(s).entry(plane.id()).orElseThrow();
            log("AIR pre-buy airCur {} cur {} canManageActor {} canManagePlayer {} isPass {}",
                    Fares.currency(s, airOwner), cur, VehicleOwnership.canManage(s, airOwner, mayorBId),
                    VehicleOwnership.canManage(s, airOwner, playerA.getUUID()), playerA.isPassenger());
            log("AIR state speed {} ground {} range {} within {} distance {} seats {}", plane.speed(), stPlane.onGround(), plane.range(), plane.within(playerA.position(), 10), playerA.position().subtract(stPlane.position()), plane.hasPassengers());
            consoleProcess(playerA, 105, new Console.Input("buy", plane.id(), 20, ""));
            long walletAfterAir = w.playerWalletBalance(playerA.getUUID(), cur);
            long nationBAfterAir = w.nationTreasuryBalance(nationB, cur);
            check(playerA.getVehicle() == stPlane && stPlane.getPassengers().size() == 2
                    && stPlane.getControllingPassenger() == pilotMob
                    && walletAfterAir == 55L && nationBAfterAir == 20L && airTrip.ledger.size() == 1,
                    "paid state aircraft passenger ticket and national treasury credit", playerA.getVehicle() == stPlane, walletAfterAir, nationBAfterAir, airTrip.ledger);
            playerA.stopRiding();

            // 5. Insufficient funds rejected & Free municipal transit (fare = 0) works without debit
            fundPlayer(s, playerA.getUUID(), cur, 5L);
            playerA.connection.teleport(0.5, 61.0, 1.0, 0, 10);
            check(!Fares.buy(Vehicle.Adapters.find(ferry), playerA, 15) && !playerA.isPassenger()
                    && w.playerWalletBalance(playerA.getUUID(), cur) == 5L,
                    "insufficient funds ticket rejected without seating or debit");
            ferryTrip.fare = 0;
            consoleProcess(playerA, 106, new Console.Input("buy", ferry.getUUID(), 0, ""));
            check(playerA.getVehicle() == ferry && w.playerWalletBalance(playerA.getUUID(), cur) == 5L,
                    "free municipal public transport boarding");
            playerA.stopRiding();
            var ferryCapt = seedForOwner(l, mayorBId, townB, ferry, fleet, ferryTrip, 0);
            Vehicle.Adapters.find(ferry).mount(ferryCapt, 0);
            ferryTrip.delay = 400;
            ferryTrip.mode = Fleet.Mode.WAIT; // Active crewed public ferry service appears on HNC Political World Map!

            // 6. Manual player-helm trawler fishing & HNC Political World Map click-planning
            trawler = NavalRegistry.VESSEL.get().create(l);
            trawler.setup(HullSpec.get(NavalTest.hull("de_trawler")), 0);
            trawler.setPos(8.5, 59.89, 30.5);
            l.addFreshEntity(trawler);
            VehicleOwnership.get(s).registerPlaced(trawler.getUUID(), playerA.getUUID(), "naval:de_trawler", l.getGameTime());
            trawlTrip = new Fleet.Trip();
            trawlTrip.actor = playerA.getUUID();
            trawlTrip.vehicle = trawlTrip.body = trawler.getUUID();
            trawlTrip.dim = l.dimension().location().toString();
            trawlTrip.name = "Elbe Trawler";
            trawlTrip.stops.add(new Fleet.Stop(new BlockPos(8, 60, 0), new BlockPos(-4, 60, 0), Fleet.Policy.PORT));
            fleet.trips.put(trawler.getUUID(), trawlTrip);

            consoleProcess(playerA, 201, new Console.Input("mapselect", trawler.getUUID(), 0, ""));
            consoleProcess(playerA, 202, new Console.Input("mapmark", trawler.getUUID(), Fleet.Policy.PASS.ordinal(), "8,15"));
            consoleProcess(playerA, 203, new Console.Input("mapmark", trawler.getUUID(), Fleet.Policy.GROUND.ordinal(), "8,30"));
            consoleProcess(playerA, 204, new Console.Input("mapmark", trawler.getUUID(), Fleet.Policy.PASS.ordinal(), "24000,24000"));
            // The fishing ground must stay the last stop, so the far waypoint after it is refused without loading chunks.
            check(trawlTrip.stops.size() == 3 && trawlTrip.stops.get(2).policy() == Fleet.Policy.GROUND
                    && !l.hasChunk(24000 >> 4, 24000 >> 4),
                    "HNC world map route planning keeps the fishing ground last without chunk loading", trawlTrip.stops);

            int helmIdx = trawler.stationsOfKind("helm").get(0);
            playerA.connection.teleport(8.5, 63.0, 28.5, 0, 10);
            trawler.useStation(playerA, helmIdx);
            if (!trawler.flag(NavalVessel.ANCHORED)) trawler.toggleAnchor(playerA);
            trawlTrip.manual = true;
            trawlTrip.mode = Fleet.Mode.FISH;
            trawlTrip.leg = 2;
            trawlTrip.timer = 50;
            var expTick = Class.forName("dev.zeorez.historicalnationsarsenal.crew.Expedition")
                    .getDeclaredMethod("tick", Fleet.class, Fleet.Trip.class, Class.forName("dev.zeorez.historicalnationsarsenal.crew.Sea"),
                            net.minecraft.world.entity.Mob.class, ServerPlayer.class);
            expTick.setAccessible(true);
            String manualErr = (String) expTick.invoke(null, fleet, trawlTrip, Vehicle.Adapters.find(trawler), null, playerA);
            check(manualErr.isEmpty() && trawler.net() > 0f, "manual player-helm trawler fishing net actuation", manualErr, trawler.net());
            boolean wasAtHelm = playerA.getVehicle() == trawler;
            playerA.stopRiding();
            double rel = playerA.getY() - trawler.getY();
            // The helm stands on the wheelhouse floor (hull y 3.26); the old fallback dropped riders from the hull top.
            check(wasAtHelm && playerA.getVehicle() == null && rel > 3.0 && rel < 3.6 && playerA.getY() < trawler.getBoundingBox().maxY - 3,
                    "player leaving the trawler helm stands on the wheelhouse floor", rel, trawler.getBoundingBox().maxY - trawler.getY());
            var allowBiome = Fishery.class.getDeclaredMethod("allowsBiome", boolean.class, boolean.class, int.class);
            allowBiome.setAccessible(true);
            boolean warmOk = (boolean) allowBiome.invoke(null, true, false, 2) && !(boolean) allowBiome.invoke(null, true, false, 1);
            boolean coldOk = (boolean) allowBiome.invoke(null, false, true, 1) && !(boolean) allowBiome.invoke(null, false, true, 2)
                    && !(boolean) allowBiome.invoke(null, false, true, 3);
            check(warmOk && coldOk, "biome-specific fish distribution rules", warmOk, coldOk);
            playerA.stopRiding();
            playerA.connection.teleport(-6, 65, -6, -35, 20);
        }

        if (tick >= 165) {
            CompoundTag ms = RouteMapLayer.currentState();
            check(ms != null && ms.getBoolean("mapView") && ms.getList("routes", 10).size() >= 2,
                    "client received HNC Political World Map route layer snapshot", ms == null ? "null" : ms.getList("routes", 10).size());
            log("CREW FINISHED {} failures", fails);
            CrewTrial.finished = true;
        }
    }

    static int step;
    static net.minecraft.client.gui.components.Button find(Minecraft mc, String key) {
        for (var c : mc.screen.children()) if (c instanceof net.minecraft.client.gui.components.Button b
                && b.getMessage().getString().equals(net.minecraft.network.chat.Component.translatable(key).getString())) return b;
        return null;
    }
    static void press(Minecraft mc, String key) { var b = find(mc, key); if (b != null) b.onPress(); }
    /** The crew button sits right after the route layer, inside the bar and over no other widget. */
    static void toolbar(Minecraft mc, String when) {
        var b = find(mc, "hna.crew.crew"); var r = find(mc, "hna.crew.map_layer");
        boolean ok = b != null && r != null && b.getX() + b.getWidth() <= mc.screen.width && b.getY() < mc.screen.height / 3
                && (b.getY() == r.getY() ? b.getX() == r.getX() + r.getWidth() + 3 : b.getX() == 6);
        if (ok) for (var c : mc.screen.children()) if (c != b && c instanceof net.minecraft.client.gui.components.AbstractWidget w
                && w.getX() < b.getX() + b.getWidth() && b.getX() < w.getX() + w.getWidth() && w.getY() < b.getY() + b.getHeight() && b.getY() < w.getY() + w.getHeight()) ok = false;
        check(ok, "crew button inside the HNC map toolbar, " + when, mc.screen.width, b == null ? "none" : b.getX() + "," + b.getY());
    }

    static void client(Minecraft mc) {
        if (CrewTrial.finished) {
            mc.stop();
            return;
        }
        if (t >= 115 && !mapOpened) {
            mapOpened = true;
            mc.options.hideGui = false;
            RouteMapLayer.openMap(null);
        }
        if (t >= 145 && mapOpened && !mapShot && mc.screen != null) {
            mapShot = true;
            NavalTestClient.shot("crew_map");
            toolbar(mc, "default scale");
        }
        if (t >= 149 && mapShot && step == 0) { step++; mc.options.guiScale().set(3); mc.resizeDisplay(); }
        if (t >= 153 && step == 1) { step++; toolbar(mc, "scale 3"); NavalTestClient.shot("crew_map_scale3"); }
        if (t >= 156 && step == 2) { step++; press(mc, "hna.crew.map_layer"); }
        if (t >= 160 && step == 3) { step++; toolbar(mc, "after a mode change"); NavalTestClient.shot("crew_map_mode"); }
    }
}
