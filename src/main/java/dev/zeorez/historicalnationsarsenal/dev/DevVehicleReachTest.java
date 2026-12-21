package dev.zeorez.historicalnationsarsenal.dev;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import mcinterface1201.BuilderEntityExisting;
import mcinterface1201.WrapperEntity;
import minecrafttransportsimulator.baseclasses.BoundingBox;
import minecrafttransportsimulator.baseclasses.EntityInteractResult;
import minecrafttransportsimulator.baseclasses.Point3D;
import minecrafttransportsimulator.entities.instances.EntityVehicleF_Physics;
import minecrafttransportsimulator.entities.instances.PartInteractable;
import minecrafttransportsimulator.entities.instances.PartSeat;
import minecrafttransportsimulator.jsondefs.JSONCollisionBox;
import minecrafttransportsimulator.jsondefs.JSONCollisionGroup;
import minecrafttransportsimulator.jsondefs.JSONVehicle;
import minecrafttransportsimulator.mcinterface.IWrapperPlayer;
import minecrafttransportsimulator.packets.instances.PacketEntityInteract;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;

/**
 * Development test of click reach (-PhnaReachTest with -PhnaVehicleTest). For every placed vehicle it stands an eye
 * 1.62 m above the ground beside each seat, door and crate (behind or in front of a centre crate), lets MTS pick the
 * box on that line of sight exactly as a client click does (EntityManager.getMultipartEntityIntersect, 3.5 m), then
 * runs MTS's own interaction packet for that box and checks the effect: the player sits in that seat, the door
 * variable toggles, or the crate is hit. A seat that can only be reached from inside is retried from the eye of a
 * seat the player already reached (MTS lets a seated player click another seat to move). Logs PASS/FAIL per target.
 */
final class DevVehicleReachTest {
    private DevVehicleReachTest() {}

    private record Target(EntityVehicleF_Physics vehicle, String kind, Object part, BoundingBox box, String var) {}

    private static final List<Target> TARGETS = new ArrayList<>();
    private static final List<PartSeat> REACHED = new ArrayList<>();
    private static int index, pass, fail;

    static void tick(MinecraftServer server, int t) {
        try { step(server, t); }
        catch (Exception e) { HistoricalNationsArsenal.LOGGER.error("[HNA reach] FAIL exception", e); }
    }

    private static void step(MinecraftServer server, int t) throws ReflectiveOperationException {
        if (server.getPlayerList().getPlayers().isEmpty()) return;
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        IWrapperPlayer wp = (IWrapperPlayer) WrapperEntity.getWrapperFor(player);
        if (t == 20) collect(player);
        if (t < 30 || index > TARGETS.size()) return;
        if (index == TARGETS.size()) {
            HistoricalNationsArsenal.LOGGER.info("[HNA reach] done: {} PASS, {} FAIL", pass, fail);
            index++;
            return;
        }
        Target tg = TARGETS.get(index++);
        boolean ok = tryFromOutside(tg, wp);
        String how = "from outside";
        if (!ok && tg.part instanceof PartSeat) {
            for (PartSeat from : REACHED) {
                if (from.vehicleOn != tg.vehicle) continue;
                Point3D eye = from.boundingBox.globalCenter.copy().add(0, 0.65, 0);
                if (attempt(tg, wp, eye, tg.box.globalCenter.copy())) { ok = true; how = "by changing seats"; break; }
            }
        }
        if (ok && tg.part instanceof PartSeat s) REACHED.add(s);
        if (ok) pass++; else { fail++; diagnose(tg); }
        HistoricalNationsArsenal.LOGGER.info("[HNA reach] {} {} {} {}", ok ? "PASS" : "FAIL", name(tg.vehicle), tg.kind, ok ? how : "");
    }

    /** What the centre-aimed click from the first standing spot meets instead of the target. */
    private static void diagnose(Target tg) {
        EntityVehicleF_Physics v = tg.vehicle;
        double[] ext = extents(v);
        Point3D lc = local(tg);
        Point3D eyeL = tg.part instanceof PartInteractable && Math.abs(lc.x) < 0.3
                ? new Point3D(0, 1.62, lc.z < 0 ? ext[2] - 0.7 : ext[1] + 0.7)
                : new Point3D((lc.x >= 0 ? 1 : -1) * (ext[0] + 0.6), 1.62, lc.z);
        Point3D eye = eyeL.copy().rotate(v.orientation).add(v.position);
        Point3D aim = tg.box.globalCenter.copy();
        Point3D dir = aim.copy().add(-eye.x, -eye.y, -eye.z);
        double len = Math.sqrt(dir.x * dir.x + dir.y * dir.y + dir.z * dir.z);
        EntityInteractResult r = v.world.getMultipartEntityIntersect(eye, eye.copy().add(dir.x / len * 3.5, dir.y / len * 3.5, dir.z / len * 3.5));
        HistoricalNationsArsenal.LOGGER.info("[HNA reach]   target local {} r={} h={} | eye local {} dist {} | hit: {}", lc,
                tg.box.widthRadius, tg.box.heightRadius, eyeL, String.format("%.2f", len),
                r == null ? "nothing" : r.entity.getClass().getSimpleName() + " box local " + r.box.localCenter
                        + (r.box.definition != null && r.box.definition.action != null ? " action " + r.box.definition.action.variable : "")
                        + " types " + r.box.collisionTypes);
    }

    /** Target position in vehicle coordinates: a part's box is centred on the part, so use its placement. */
    private static Point3D local(Target tg) {
        if (tg.part instanceof minecrafttransportsimulator.entities.instances.APart p) return p.placementDefinition.pos;
        return tg.box.localCenter;
    }

    private static String name(EntityVehicleF_Physics v) {
        return v.definition.systemName;
    }

    private static void collect(ServerPlayer player) throws ReflectiveOperationException {
        Field f = BuilderEntityExisting.class.getDeclaredField("entity");
        f.setAccessible(true);
        for (Entity en : player.serverLevel().getAllEntities()) {
            if (!(en instanceof BuilderEntityExisting b) || !(f.get(b) instanceof EntityVehicleF_Physics v)) continue;
            int i = 0;
            for (Object o : v.allParts) {
                if (o instanceof PartSeat s) TARGETS.add(new Target(v, "seat" + (i++) + (s.placementDefinition.isController ? " (driver)" : ""), s, s.boundingBox, null));
                else if (o instanceof PartInteractable c) TARGETS.add(new Target(v, "crate", c, c.boundingBox, null));
            }
            java.util.Set<String> doors = new java.util.LinkedHashSet<>();
            for (BoundingBox box : v.collisionBoxes) {
                if (box.definition != null && box.definition.action != null && doors.add(box.definition.action.variable))
                    TARGETS.add(new Target(v, "door " + box.definition.action.variable, null, box, box.definition.action.variable));
            }
        }
        HistoricalNationsArsenal.LOGGER.info("[HNA reach] {} targets", TARGETS.size());
    }

    /** Half width and front/back of the vehicle body from its definition (local metres). */
    private static double[] extents(EntityVehicleF_Physics v) {
        double half = 0.8, front = 2, back = -2;
        for (JSONCollisionGroup g : ((JSONVehicle) v.definition).collisionGroups) {
            for (JSONCollisionBox c : g.collisions) {
                if (c.action != null) continue;
                half = Math.max(half, Math.abs(c.pos.x) + c.width / 2);
                front = Math.max(front, c.pos.z + c.width / 2);
                back = Math.min(back, c.pos.z - c.width / 2);
            }
        }
        return new double[]{half, front, back};
    }

    private static boolean tryFromOutside(Target tg, IWrapperPlayer wp) {
        EntityVehicleF_Physics v = tg.vehicle;
        double[] ext = extents(v);
        Point3D lc = local(tg);
        List<Point3D> eyes = new ArrayList<>();
        if (tg.part instanceof PartInteractable && Math.abs(lc.x) < 0.3) {
            eyes.add(new Point3D(0, 1.62, lc.z < 0 ? ext[2] - 0.7 : ext[1] + 0.7));
        } else {
            double s = lc.x >= 0 ? 1 : -1;
            eyes.add(new Point3D(s * (ext[0] + 0.6), 1.62, lc.z));
            if (Math.abs(lc.x) < 0.05) eyes.add(new Point3D(-s * (ext[0] + 0.6), 1.62, lc.z));
        }
        double[][] aims = {{0, 0, 0}, {0, 0.8, 0}, {-0.6, 0.8, -0.6}, {0.6, 0.8, 0.6}, {-0.6, 0.8, 0.6}, {0.6, 0.8, -0.6}};
        for (Point3D eyeLocal : eyes) {
            Point3D eye = eyeLocal.copy().rotate(v.orientation).add(v.position);
            for (double[] a : aims) {
                Point3D aim = tg.box.globalCenter.copy().add(a[0] * tg.box.widthRadius, a[1] * tg.box.heightRadius, a[2] * tg.box.depthRadius);
                if (attempt(tg, wp, eye, aim)) return true;
            }
        }
        return false;
    }

    /** One click: MTS picks the box on the line eye -> aim (3.5 m reach); true when it is the target and works. */
    private static boolean attempt(Target tg, IWrapperPlayer wp, Point3D eye, Point3D aim) {
        Point3D dir = aim.copy().add(-eye.x, -eye.y, -eye.z);
        double len = Math.sqrt(dir.x * dir.x + dir.y * dir.y + dir.z * dir.z);
        Point3D end = eye.copy().add(dir.x / len * 3.5, dir.y / len * 3.5, dir.z / len * 3.5);
        EntityInteractResult r = tg.vehicle.world.getMultipartEntityIntersect(eye, end);
        if (r == null) return false;
        if (tg.var != null) {
            if (r.box.definition == null || r.box.definition.action == null || !tg.var.equals(r.box.definition.action.variable)) return false;
            boolean before = tg.vehicle.getOrCreateVariable(tg.var).isActive;
            new PacketEntityInteract(r.entity, wp, r.box, false, true).handle(r.entity.world, r.entity, wp);
            boolean after = tg.vehicle.getOrCreateVariable(tg.var).isActive;
            if (after != before)    // close it again
                new PacketEntityInteract(r.entity, wp, r.box, false, true).handle(r.entity.world, r.entity, wp);
            return after != before;
        }
        if (r.entity != tg.part) return false;
        if (tg.part instanceof PartSeat seat) {
            new PacketEntityInteract(r.entity, wp, r.box, false, true).handle(r.entity.world, r.entity, wp);
            boolean seated = seat.rider != null && seat.rider.getID().equals(wp.getID());
            if (seated) seat.removeRider();
            return seated;
        }
        return true;    // crate: the click reaches it (opening the GUI needs a client)
    }
}
