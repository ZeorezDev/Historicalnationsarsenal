package dev.zeorez.historicalnationsarsenal.naval;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.level.BlockEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Sea ice in front of an icebreaker. Only the footprint of the moving hull is examined, a few blocks are opened per tick, and every
 * one of them passes HNC territory, claims, parcels, war-flag zones, spawn protection and the ordinary block-break event first.
 */
final class Icebreaking {
    private Icebreaking() {}

    /** CLEAR: nothing left in the way. WORKING: ice is still giving way, hold position this tick. Ice that may not be broken stays solid. */
    enum Result { CLEAR, WORKING }

    static boolean isIce(BlockState s) {
        return s.is(Blocks.ICE) || s.is(Blocks.FROSTED_ICE) || s.is(Blocks.PACKED_ICE) || s.is(Blocks.BLUE_ICE);
    }

    static Result open(ServerLevel level, NavalVessel v, VesselPose next, double speed) {
        if (!NavalConfig.server(NavalConfig.ICE_BREAKING, true)) return Result.CLEAR;
        HullSpec s = v.spec();
        int strength = s.icebreaker(), thickest = Math.max(1, NavalConfig.iceThickness() - (strength > 1 ? 0 : 1));
        int budget = 4 + 5 * strength, broken = 0;
        double half = s.length() / 2, hb = s.beam() / 2 + .35;
        int top = Mth.floor(v.getY() + .2), r = Mth.ceil(s.halfDiagonal()) + 1;
        ServerPlayer actor = null;
        Map<Long, Boolean> allowed = new HashMap<>();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        boolean waiting = false;
        for (int x = Mth.floor(next.x) - r; x <= Mth.floor(next.x) + r; x++) for (int z = Mth.floor(next.z) - r; z <= Mth.floor(next.z) + r; z++) {
            Vec3 l = next.toLocal(x + .5, next.y, z + .5);
            if (Math.abs(l.x) > hb + .5 || Math.abs(l.z) > half + 1.3) continue;
            // the flared bow narrows: leave ice that the stem will not touch yet
            double bow = half - Math.abs(l.z);
            if (bow < s.beam() * .9 && Math.abs(l.x) > hb * Math.max(.3, bow / (s.beam() * .9)) + .6) continue;
            if (!level.isLoaded(p.set(x, top, z))) continue;
            int y = Integer.MIN_VALUE;
            for (int q = top + 1; q >= top - 1; q--) if (isIce(level.getBlockState(p.setY(q)))) { y = q; break; }
            if (y == Integer.MIN_VALUE) continue;
            int depth = 0;
            boolean soft = true;
            while (depth <= thickest && isIce(level.getBlockState(p.setY(y - depth)))) {
                BlockState st = level.getBlockState(p);
                soft &= !st.is(Blocks.BLUE_ICE) && (strength > 1 || !st.is(Blocks.PACKED_ICE));
                depth++;
            }
            // floating natural ice only: anything else (ice on land, ice walls, thick bergs) stays solid
            if (!soft || depth > thickest || !level.getFluidState(p.setY(y - depth)).is(FluidTags.WATER)) continue;
            if (broken >= budget) { waiting = true; continue; }
            if (actor == null) actor = actor(level, v);
            ServerPlayer who = actor;
            BlockPos at = new BlockPos(x, y, z);
            if (!allowed.computeIfAbsent(net.minecraft.world.level.ChunkPos.asLong(at), k -> permitted(level, at, who))) continue;
            if (level.getServer().isUnderSpawnProtection(level, at, who) || !level.getWorldBorder().isWithinBounds(at)) continue;
            BlockState ice = level.getBlockState(at);
            if (MinecraftForge.EVENT_BUS.post(new BlockEvent.BreakEvent(level, at, ice, who))) continue;
            for (int i = 0; i < depth; i++) level.setBlock(at.below(i), Blocks.WATER.defaultBlockState(), 3);
            if (level.getBlockState(at.above()).is(Blocks.SNOW)) level.setBlock(at.above(), Blocks.AIR.defaultBlockState(), 3);
            broken += depth;
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ice), x + .5, y + 1, z + .5, 5, .4, .15, .4, .12);
        }
        if (broken > 0) {
            Vec3 stem = next.toWorld(0, .2, Math.signum(speed == 0 ? 1 : speed) * half);
            level.sendParticles(ParticleTypes.SNOWFLAKE, stem.x, stem.y, stem.z, 10, s.beam() * .35, .4, s.beam() * .35, .05);
            v.crackIce(level, stem);
        }
        return waiting || broken >= budget ? Result.WORKING : Result.CLEAR;
    }

    private static boolean permitted(ServerLevel level, BlockPos at, ServerPlayer who) { return HncBridge.canAssemble(level, at, who.getUUID()); }

    /** The helmsman answers for the ice; an NPC captain acts in the name of the vessel's registered owner or driver. */
    private static ServerPlayer actor(ServerLevel level, NavalVessel v) {
        for (Entity e : v.getPassengers()) if (e instanceof ServerPlayer sp && v.seatKind(sp).equals("helm")) return sp;
        UUID id = VehicleOwnership.get(level.getServer()).entry(v.getUUID()).map(VehicleOwnership.Entry::owner).orElse(v.getUUID());
        return FakePlayerFactory.get(level, new GameProfile(id, "[HNA icebreaker]"));
    }
}
