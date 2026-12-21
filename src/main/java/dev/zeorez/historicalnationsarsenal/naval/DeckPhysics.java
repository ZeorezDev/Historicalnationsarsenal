package dev.zeorez.historicalnationsarsenal.naval;

import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Moving-platform support for every vessel.
 * <ul>
 *   <li>A per-level index of loaded vessels (no world scans).</li>
 *   <li>Exact collision against each hull's boxes in the vessel's own collision frame ({@link VesselPose#toFrame}):
 *   the entity's movement is transformed into the frame, collided against the hull boxes with vanilla rules (axis
 *   order, step-up), then transformed back. Unlike world-aligned voxel columns this does not shift as the hull turns,
 *   so doorways keep their width and walls stay solid at any heading.</li>
 *   <li>Depenetration: anything that ends a tick slightly inside a deck or wall (the deck rocked up into its feet, a
 *   turn swept a wall into it) is pushed out along the shortest way first, because vanilla collision ignores boxes an
 *   entity already overlaps.</li>
 *   <li>Carrying: entities standing on or walking inside a vessel move with it, turn included.</li>
 * </ul>
 */
public final class DeckPhysics {
    private DeckPhysics() {}

    private static final Map<Level, Set<NavalVessel>> INDEX = Collections.synchronizedMap(new WeakHashMap<>());
    // Index the entire swept disc so turns do not invalidate the deck broad phase. A 6-block
    // apron covers normal walking, small entity bounds and step-up/depenetration queries.
    private record Cells(int x0,int z0,int x1,int z1) {}
    private static final class Grid {
        final Map<Long,Set<NavalVessel>> buckets=new ConcurrentHashMap<>();
        final Map<NavalVessel,Cells> extents=new ConcurrentHashMap<>();
        void update(NavalVessel v,Cells next) {
            Cells prev=extents.get(v);
            if(java.util.Objects.equals(prev,next)) return;
            if(prev!=null) {
                for(int x=prev.x0;x<=prev.x1;x++) for(int z=prev.z0;z<=prev.z1;z++) {
                    long key=net.minecraft.world.level.ChunkPos.asLong(x,z);
                    Set<NavalVessel> bucket=buckets.get(key);
                    if(bucket!=null && bucket.remove(v) && bucket.isEmpty()) buckets.remove(key);
                }
                extents.remove(v);
            }
            if(next==null) return;
            extents.put(v,next);
            for(int x=next.x0;x<=next.x1;x++) for(int z=next.z0;z<=next.z1;z++)
                buckets.computeIfAbsent(net.minecraft.world.level.ChunkPos.asLong(x,z),k->ConcurrentHashMap.newKeySet()).add(v);
        }
    }
    private static final Map<Level,Grid> GRIDS=Collections.synchronizedMap(new WeakHashMap<>());
    private static int cell(double x) {return net.minecraft.util.Mth.floor(x) >> 5;}
    static void update(NavalVessel v) {
        if(v.spec()==null || v.isRemoved()) return;
        double r=v.spec().halfDiagonal()+6;
        GRIDS.computeIfAbsent(v.level(),l->new Grid()).update(v,new Cells(cell(v.getX()-r),cell(v.getZ()-r),
                cell(v.getX()+r),cell(v.getZ()+r)));
    }
    public static Set<NavalVessel> nearby(Level level,double x,double z) {
        Grid grid=GRIDS.get(level);
        return grid==null ? Set.of() : grid.buckets.getOrDefault(net.minecraft.world.level.ChunkPos.asLong(cell(x),cell(z)),Set.of());
    }
    /** Deepest overlap that is resolved by pushing the entity out; deeper means it is really inside (e.g. a hold). */
    private static final double MAX_PUSH = 0.6;
    private static final double EPS = 1e-7;

    public static void add(NavalVessel v) { INDEX.computeIfAbsent(v.level(), l -> ConcurrentHashMap.newKeySet()).add(v); update(v); }
    public static void remove(NavalVessel v) {
        Set<NavalVessel> set = INDEX.get(v.level());
        if (set != null) set.remove(v);
        Grid grid=GRIDS.get(v.level());
        if(grid!=null) grid.update(v,null);
    }
    public static Set<NavalVessel> vessels(Level level) {
        Set<NavalVessel> set = INDEX.get(level);
        return set == null ? Set.of() : set;
    }

    private static boolean exempt(Entity e) {
        // Players move client-side; the server trusts their reported deck position instead of re-colliding against a
        // vessel pose that is a few milliseconds older than the one the client walked on (avoids rubber-banding).
        return e instanceof NavalVessel || e.isPassenger() || e.noPhysics || e instanceof ServerPlayer;
    }

    /**
     * Limits a movement that vanilla collision already allowed ({@code allowed}) by the hulls of nearby vessels, adding
     * any depenetration push and deck step-up. Called at the end of {@code Entity.collide}.
     */
    public static Vec3 collide(Entity e, Vec3 wanted, Vec3 allowed) {
        if (exempt(e)) return allowed;
        Set<NavalVessel> set = allowed.horizontalDistanceSqr() > 9 || e.getBbWidth()>3 ? vessels(e.level()) : nearby(e.level(),e.getX(),e.getZ());
        if (set.isEmpty()) return allowed;
        Vec3 result = allowed;
        AABB swept = e.getBoundingBox().expandTowards(allowed).inflate(1);
        for (NavalVessel v : set) {
            if (v.isRemoved() || v.spec() == null || !v.getBoundingBox().intersects(swept)) continue;
            result = collideOne(v, v.pose(), e, result);
        }
        return result;
    }

    private static Vec3 collideOne(NavalVessel v, VesselPose pose, Entity e, Vec3 world) {
        HullSpec s = v.spec();
        AABB wb = e.getBoundingBox();
        double hw = e.getBbWidth() / 2, h = wb.getYsize();
        Vec3 feet = pose.toFrame((wb.minX + wb.maxX) / 2, wb.minY, (wb.minZ + wb.maxZ) / 2);
        AABB box = new AABB(feet.x - hw, feet.y, feet.z - hw, feet.x + hw, feet.y + h, feet.z + hw);
        Vec3 move = pose.frameDelta(world);
        AABB reach = box.expandTowards(move).inflate(1.2);
        List<AABB> near = new ArrayList<>();
        for (HullSpec.Box b : s.solids()) {
            if (b.x1() > reach.minX && b.x0() < reach.maxX && b.y1() > reach.minY && b.y0() < reach.maxY && b.z1() > reach.minZ && b.z0() < reach.maxZ)
                near.add(new AABB(b.x0(), b.y0(), b.z0(), b.x1(), b.y1(), b.z1()));
        }
        if (near.isEmpty()) return world;

        Vec3 push = depenetrate(box, near);
        if (push != Vec3.ZERO) box = box.move(push);

        List<VoxelShape> shapes = new ArrayList<>(near.size());
        for (AABB b : near) shapes.add(Shapes.create(b));
        Vec3 m = collideBoxes(move, box, shapes);
        double step = e.maxUpStep();
        boolean blockedH = !same(m.x, move.x) || !same(m.z, move.z);
        boolean landing = move.y < 0 && !same(m.y, move.y);
        if (step > 0 && blockedH && (e.onGround() || landing)) {
            Vec3 up = collideBoxes(new Vec3(move.x, step, move.z), box, shapes);
            Vec3 lift = collideBoxes(new Vec3(0, step, 0), box.expandTowards(move.x, 0, move.z), shapes);
            if (lift.y < step) {
                Vec3 across = collideBoxes(new Vec3(move.x, 0, move.z), box.move(lift), shapes).add(lift);
                if (across.horizontalDistanceSqr() > up.horizontalDistanceSqr()) up = across;
            }
            if (up.horizontalDistanceSqr() > m.horizontalDistanceSqr() + EPS) {
                Vec3 down = collideBoxes(new Vec3(0, -up.y + move.y, 0), box.move(up), shapes);
                m = up.add(down);
            }
        }
        if (same(m.x, move.x) && same(m.y, move.y) && same(m.z, move.z) && push == Vec3.ZERO) return world;
        return pose.worldDelta(m.add(push));
    }

    private static boolean same(double a, double b) { return Math.abs(a - b) < 1e-9; }

    /** Shortest push out of boxes the entity slightly overlaps: up onto a deck within a step, or sideways off a wall. */
    static Vec3 depenetrate(AABB box, List<AABB> boxes) {
        double px = 0, py = 0, pz = 0;
        for (int pass = 0; pass < 3; pass++) {
            boolean moved = false;
            for (AABB b : boxes) {
                AABB cur = box.move(px, py, pz);
                if (!(b.maxX > cur.minX + EPS && b.minX < cur.maxX - EPS && b.maxY > cur.minY + EPS && b.minY < cur.maxY - EPS
                        && b.maxZ > cur.minZ + EPS && b.minZ < cur.maxZ - EPS)) continue;
                double up = b.maxY - cur.minY;
                double east = b.maxX - cur.minX, west = cur.maxX - b.minX;
                double south = b.maxZ - cur.minZ, north = cur.maxZ - b.minZ;
                double best = Double.MAX_VALUE; int axis = -1; double sign = 0;
                if (up <= MAX_PUSH && b.minY <= cur.minY + EPS) { best = up; axis = 1; sign = 1; }
                if (east < best && east <= MAX_PUSH) { best = east; axis = 0; sign = 1; }
                if (west < best && west <= MAX_PUSH) { best = west; axis = 0; sign = -1; }
                if (south < best && south <= MAX_PUSH) { best = south; axis = 2; sign = 1; }
                if (north < best && north <= MAX_PUSH) { best = north; axis = 2; sign = -1; }
                if (axis < 0) continue;
                double d = (best + 1e-4) * sign;
                if (axis == 0) px += d; else if (axis == 1) py += d; else pz += d;
                moved = true;
            }
            if (!moved) break;
        }
        return px == 0 && py == 0 && pz == 0 ? Vec3.ZERO : new Vec3(px, py, pz);
    }

    /** Vanilla's shape collision order: Y first, then the larger horizontal axis last. */
    static Vec3 collideBoxes(Vec3 v, AABB box, List<VoxelShape> shapes) {
        double x = v.x, y = v.y, z = v.z;
        if (y != 0) { y = Shapes.collide(Direction.Axis.Y, box, shapes, y); if (y != 0) box = box.move(0, y, 0); }
        boolean zFirst = Math.abs(x) < Math.abs(z);
        if (zFirst && z != 0) { z = Shapes.collide(Direction.Axis.Z, box, shapes, z); if (z != 0) box = box.move(0, 0, z); }
        if (x != 0) { x = Shapes.collide(Direction.Axis.X, box, shapes, x); if (!zFirst && x != 0) box = box.move(x, 0, 0); }
        if (!zFirst && z != 0) z = Shapes.collide(Direction.Axis.Z, box, shapes, z);
        return new Vec3(x, y, z);
    }

    /**
     * True when the entity's feet are inside the vessel's footprint and at most {@code reach} above a solid surface of
     * the vessel: standing on a deck, walking a corridor or in mid-jump above either.
     */
    public static boolean aboard(NavalVessel v, VesselPose pose, Entity e, double reach) {
        HullSpec s = v.spec();
        Vec3 l = pose.toFrame(e.getX(), e.getY(), e.getZ());
        if (Math.abs(l.x) > s.beam() / 2 + .5 || Math.abs(l.z) > s.length() / 2 + .5) return false;
        double best = Double.MAX_VALUE;
        for (HullSpec.Box b : s.solids()) {
            if (!b.containsXZ(l.x, l.z, .31)) continue;
            double gap = l.y - b.y1();
            if (gap >= -.35 && gap < best) best = gap;
        }
        return best <= reach;
    }

    /** Moves an entity by the vessel's motion between two poses, turn included, keeping it fixed in the collision frame. */
    public static void carry(Entity e, VesselPose before, VesselPose after) {
        Vec3 l = before.toFrame(e.getX(), e.getY(), e.getZ());
        Vec3 w = after.fromFrame(l.x, l.y, l.z);
        double dyaw = Math.toDegrees(after.yaw - before.yaw);
        e.setPos(w.x, w.y, w.z);
        if (dyaw != 0) {
            e.setYRot(e.getYRot() + (float) dyaw);
            e.setYHeadRot(e.getYHeadRot() + (float) dyaw);
            if (e instanceof LivingEntity living) living.yBodyRot += (float) dyaw;
        }
    }

    /** True when the world point lies inside an enclosed dry compartment of a live (non-sinking, oxygenated) vessel. */
    public static boolean inDryPoint(Level level, double wx, double wy, double wz) {
        Set<NavalVessel> set = nearby(level,wx,wz);
        if (set.isEmpty()) return false;
        for (NavalVessel v : set) {
            HullSpec s = v.spec();
            if (v.isRemoved() || s == null || s.rooms().isEmpty() || v.flag(NavalVessel.SINKING)) continue;
            if (s.submarine() && v.oxygen() <= 0f) continue;
            if (!v.getBoundingBox().inflate(1.5, 2.5, 1.5).contains(wx, wy, wz)) continue;
            Vec3 l = v.pose().toFrame(wx, wy, wz);
            for (HullSpec.Box r : s.rooms()) {
                if (r.contains(l.x, l.y, l.z)) return true;
            }
        }
        return false;
    }

    /** True when an entity (walking or seated) is inside an enclosed dry compartment of a live vessel. */
    public static boolean inDryCompartment(Entity e) {
        if (e == null || e instanceof NavalVessel || e instanceof NavalShell) return false;
        if (e.getVehicle() instanceof NavalVessel v && v.spec() != null && !v.flag(NavalVessel.SINKING)) {
            if (v.spec().submarine() && v.oxygen() <= 0f) return false;
            Integer si = v.seats().get(e.getUUID());
            if (si != null && si >= 0 && si < v.spec().stations().size()) {
                HullSpec.Station st = v.spec().stations().get(si);
                for (HullSpec.Box r : v.spec().rooms()) {
                    if (r.contains(st.tx(), st.ty() + 0.5, st.tz())) return true;
                }
            }
        }
        return inDryPoint(e.level(), e.getX(), e.getEyeY(), e.getZ())
                || inDryPoint(e.level(), e.getX(), e.getY() + 0.25, e.getZ());
    }
}
