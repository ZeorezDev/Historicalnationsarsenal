package dev.zeorez.historicalnationsarsenal.naval;

import net.minecraft.world.phys.Vec3;

/**
 * Rigid transform of a vessel: world = origin + Ry(-yaw) * Rx(-pitch) * Rz(roll) * local. Yaw uses Minecraft's
 * convention (radians, 0 = facing +Z), pitch is positive bow up and roll positive port side up. The renderer applies
 * the same rotations, so collision, carrying, stations and the model never disagree.
 */
public final class VesselPose {
    public final double x, y, z, yaw, pitch, roll;
    private final double m00, m01, m02, m10, m11, m12, m20, m21, m22;

    public VesselPose(double x, double y, double z, double yaw, double pitch, double roll) {
        this.x = x; this.y = y; this.z = z; this.yaw = yaw; this.pitch = pitch; this.roll = roll;
        double cy = Math.cos(yaw), sy = Math.sin(yaw);
        double cp = Math.cos(-pitch), sp = Math.sin(-pitch);
        double cr = Math.cos(roll), sr = Math.sin(roll);
        // Ry(-yaw): [cy 0 -sy; 0 1 0; sy 0 cy]   Rx(a): [1 0 0; 0 ca -sa; 0 sa ca]   Rz(r): [cr -sr 0; sr cr 0; 0 0 1]
        double a00 = cy, a02 = -sy, a20 = sy, a22 = cy;
        // B = Rx * Rz
        double b00 = cr, b01 = -sr, b02 = 0;
        double b10 = cp * sr, b11 = cp * cr, b12 = -sp;
        double b20 = sp * sr, b21 = sp * cr, b22 = cp;
        m00 = a00 * b00 + a02 * b20; m01 = a00 * b01 + a02 * b21; m02 = a00 * b02 + a02 * b22;
        m10 = b10; m11 = b11; m12 = b12;
        m20 = a20 * b00 + a22 * b20; m21 = a20 * b01 + a22 * b21; m22 = a20 * b02 + a22 * b22;
    }

    // ---- collision frame: the hull's yaw rotation plus the deck's pitch/roll as a vertical shear.
    // Deck heights are exact, walls stay vertical and gravity stays straight down, so nothing slides on a rolling deck.

    /** World point to collision-frame coordinates (x port, y up from the tilted waterline plane, z bow). */
    public Vec3 toFrame(double wx, double wy, double wz) {
        double dx = wx - x, dz = wz - z;
        double cy = Math.cos(yaw), sy = Math.sin(yaw);
        double lx = cy * dx + sy * dz, lz = -sy * dx + cy * dz;
        return new Vec3(lx, (wy - y - m10 * lx - m12 * lz) / m11, lz);
    }

    public Vec3 fromFrame(double lx, double ly, double lz) {
        double cy = Math.cos(yaw), sy = Math.sin(yaw);
        return new Vec3(x + cy * lx - sy * lz, y + m11 * ly + m10 * lx + m12 * lz, z + sy * lx + cy * lz);
    }

    /** A world displacement expressed in the collision frame. */
    public Vec3 frameDelta(Vec3 d) {
        double cy = Math.cos(yaw), sy = Math.sin(yaw);
        double lx = cy * d.x + sy * d.z, lz = -sy * d.x + cy * d.z;
        return new Vec3(lx, (d.y - m10 * lx - m12 * lz) / m11, lz);
    }

    public Vec3 worldDelta(Vec3 l) {
        double cy = Math.cos(yaw), sy = Math.sin(yaw);
        return new Vec3(cy * l.x - sy * l.z, m11 * l.y + m10 * l.x + m12 * l.z, sy * l.x + cy * l.z);
    }

    public Vec3 toWorld(double lx, double ly, double lz) {
        return new Vec3(x + m00 * lx + m01 * ly + m02 * lz, y + m10 * lx + m11 * ly + m12 * lz, z + m20 * lx + m21 * ly + m22 * lz);
    }

    public Vec3 toLocal(double wx, double wy, double wz) {
        double dx = wx - x, dy = wy - y, dz = wz - z;
        // inverse of a rotation matrix is its transpose
        return new Vec3(m00 * dx + m10 * dy + m20 * dz, m01 * dx + m11 * dy + m21 * dz, m02 * dx + m12 * dy + m22 * dz);
    }

    /** World height of the local point (lx, ly, lz) at its own horizontal position: used for tilted deck columns. */
    public double heightAt(double lx, double ly, double lz) { return y + m10 * lx + m11 * ly + m12 * lz; }

    public Vec3 forward() { return new Vec3(-Math.sin(yaw), 0, Math.cos(yaw)); }
}
