package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * A finished vessel waiting to be launched. In survival the kit comes out of a registered shipyard; creative players
 * may launch on open water. The launch is refused unless the whole hull fits in water without touching terrain,
 * buildings, entities or another vessel.
 */
public class NavalKitItem extends Item {
    private final String hull;

    public NavalKitItem(String hull, Properties p) { super(p); this.hull = hull; }

    public String hull() { return hull; }

    @Override public Component getName(ItemStack stack) {
        return Component.translatable("item.historical_nations_arsenal.vessel_kit", Component.translatable(NavalRegistry.nameKey(hull)));
    }

    @Override public void appendHoverText(ItemStack stack, Level level, List<Component> tip, TooltipFlag flag) {
        HullSpec s = HullSpec.get(hull);
        if (s == null) return;
        tip.add(Component.translatable("naval.historical_nations_arsenal.kit_size", fmt(s.length()), fmt(s.beam()), fmt(s.draft())).withStyle(ChatFormatting.GRAY));
        tip.add(Component.translatable("naval.historical_nations_arsenal.category." + s.category()).withStyle(ChatFormatting.DARK_AQUA));
        tip.add(Component.translatable("naval.historical_nations_arsenal.kit_year", s.year()).withStyle(ChatFormatting.DARK_GRAY));
        var entry = dev.zeorez.historicalnationsarsenal.content.ContentRegistry.catalog().get(hull + "_kit").orElse(null);
        String about = "item.historical_nations_arsenal." + hull + "_kit.desc";
        if (net.minecraft.locale.Language.getInstance().has(about) && entry != null && entry.gameplay().getString("origin", null) != null) {
            tip.add(Component.translatable(about).withStyle(ChatFormatting.GRAY));
            tip.add(Component.translatable("naval.historical_nations_arsenal.status_" + entry.gameplay().getString("origin", "domestic")).withStyle(ChatFormatting.GOLD));
            if (s.fishing()) tip.add(Component.translatable("naval.historical_nations_arsenal.kit_fishing").withStyle(ChatFormatting.DARK_AQUA));
            if (s.icebreaker() > 0) tip.add(Component.translatable("naval.historical_nations_arsenal.kit_icebreaker").withStyle(ChatFormatting.DARK_AQUA));
            if (s.submarine()) tip.add(Component.translatable("naval.historical_nations_arsenal.kit_submarine").withStyle(ChatFormatting.DARK_AQUA));
        }
        tip.add(Component.translatable("naval.historical_nations_arsenal.kit_controls").withStyle(ChatFormatting.DARK_GRAY));
        tip.add(Component.translatable("naval.historical_nations_arsenal.kit_use").withStyle(ChatFormatting.DARK_GRAY));
    }
    private static String fmt(double v) { return String.format(java.util.Locale.ROOT, "%.1f", v); }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        HitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
        if (!(hit instanceof BlockHitResult bh) || hit.getType() != HitResult.Type.BLOCK) return InteractionResultHolder.pass(stack);
        if (level.isClientSide) return InteractionResultHolder.success(stack);
        ServerPlayer sp = (ServerPlayer) player;
        HullSpec s = HullSpec.get(hull);
        if (s == null) return InteractionResultHolder.fail(stack);
        boolean yard = !sp.isCreative() || !NavalConfig.server(NavalConfig.CREATIVE_DEPLOY_ANYWHERE, true);
        BarrelBlockEntity stock = null;
        if (yard) {
            if (!(level.getBlockEntity(bh.getBlockPos()) instanceof BarrelBlockEntity store)) {
                Shipyard.tell(sp,"barrel");
                return InteractionResultHolder.fail(stack);
            }
            if (!Shipyard.ready(sp,store,s,sp.getDirection(),stack)) return InteractionResultHolder.fail(stack);
            stock = store;
        }
        float yaw = yard ? sp.getDirection().toYRot() : Mth.wrapDegrees(player.getYRot());
        Vec3 fwd = Vec3.directionFromRotation(0, yaw);
        Vec3 centre = Vec3.atCenterOf(yard ? bh.getBlockPos().below() : bh.getBlockPos()).add(fwd.scale(s.length() / 2 + (yard ? 2.5 : 1.5)));
        String problem = launchProblem((ServerLevel) level, s, centre, yaw);
        if (problem != null) {
            sp.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.launch." + problem), true);
            return InteractionResultHolder.fail(stack);
        }
        NavalVessel v = NavalRegistry.VESSEL.get().create(level);
        if (v == null) return InteractionResultHolder.fail(stack);
        double surface = surfaceAt((ServerLevel) level, BlockPos.containing(centre));
        v.setPos(centre.x, surface, centre.z);
        v.setup(s, yaw);
        if (!level.addFreshEntity(v)) return InteractionResultHolder.fail(stack);
        if (stock != null) {
            if (stock.isRemoved() || !Shipyard.materials(stock,s) || sp.getItemInHand(hand)!=stack || stack.isEmpty()) {
                v.discard();
                return InteractionResultHolder.fail(stack);
            }
            Shipyard.consume(stock,net.minecraft.world.item.Items.IRON_BLOCK,Shipyard.steel(s));
            Shipyard.consume(stock,net.minecraft.world.item.Items.OAK_LOG,Shipyard.timber(s));
        }
        VehicleOwnership.get(sp.server).registerPlaced(v.getUUID(), sp.getUUID(), "naval:" + s.id(), level.getGameTime());
        level.playSound(null, centre.x, surface, centre.z, SoundEvents.GENERIC_SPLASH, SoundSource.NEUTRAL, 2f, .6f);
        if (yard || !sp.getAbilities().instabuild) stack.shrink(1);
        sp.displayClientMessage(Component.translatable("naval.historical_nations_arsenal.launched", Component.translatable(NavalRegistry.nameKey(s.id()))), true);
        return InteractionResultHolder.consume(stack);
    }

    static double surfaceAt(ServerLevel level, BlockPos p) {
        BlockPos.MutableBlockPos m = p.mutable();
        for (int i = 0; i < 6 && level.getFluidState(m.above()).is(FluidTags.WATER); i++) m.move(0, 1, 0);
        while (!level.getFluidState(m).is(FluidTags.WATER) && m.getY() > p.getY() - 4) m.move(0, -1, 0);
        return m.getY() + level.getFluidState(m).getHeight(level, m);
    }

    /** null when the hull fits; otherwise a localisation suffix explaining what is in the way. */
    public static String launchProblem(ServerLevel level, HullSpec s, Vec3 centre, float yaw) {
        BlockPos c = BlockPos.containing(centre);
        if (!level.isLoaded(c)) return "unloaded";
        if (!level.getFluidState(c).is(FluidTags.WATER) && !level.getFluidState(c.below()).is(FluidTags.WATER)) return "no_water";
        double surface = surfaceAt(level, c);
        VesselPose pose = new VesselPose(centre.x, surface, centre.z, Math.toRadians(yaw), 0, 0);
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        double beam = s.launchBeam();
        int radius = Mth.ceil(Math.hypot(s.length(), beam)/2)+1;
        double margin = .5*(Math.abs(Math.cos(pose.yaw))+Math.abs(Math.sin(pose.yaw)));
        for (int x=c.getX()-radius; x<=c.getX()+radius; x++) for (int z=c.getZ()-radius; z<=c.getZ()+radius; z++) {
            Vec3 local=pose.toLocal(x+.5,surface,z+.5);
            if (Math.abs(local.x)>=beam/2+margin-1e-5 || Math.abs(local.z)>=s.length()/2+margin-1e-5) continue;
            if (!level.isLoaded(p.set(x,c.getY(),z))) return "unloaded";
            for (int y=Mth.floor(surface-s.draft());y<=Mth.floor(surface+s.height());y++) {
                p.setY(y);
                if (level.isOutsideBuildHeight(p)) return "obstructed";
                if (y<surface-.2 && !level.getFluidState(p).is(FluidTags.WATER)) return "too_shallow";
                if (!level.getBlockState(p).getCollisionShape(level,p).isEmpty()) return "obstructed";
            }
        }
        for (NavalVessel o : DeckPhysics.vessels(level))
            if (o.spec() != null && NavalVessel.overlaps(pose, s, o.pose(), o.spec())) return "vessel";
        for (Entity e : level.getEntities((Entity) null, new net.minecraft.world.phys.AABB(centre, centre).inflate(s.halfDiagonal(), s.height(), s.halfDiagonal()),
                e -> !(e instanceof NavalVessel) && (e.isPickable() || e instanceof net.minecraft.world.entity.LivingEntity)))
            if (Math.abs(pose.toLocal(e.getX(), e.getY(), e.getZ()).x) < beam / 2 + e.getBbWidth()*.71 && Math.abs(pose.toLocal(e.getX(), e.getY(), e.getZ()).z) < s.length() / 2 + e.getBbWidth()*.71)
                return "entity";
        return null;
    }
}
