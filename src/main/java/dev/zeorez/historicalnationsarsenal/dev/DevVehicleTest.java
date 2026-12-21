package dev.zeorez.historicalnationsarsenal.dev;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Development aid for vehicle acceptance tests. Only active when the JVM is started with
 * {@code -Dhna.vehicletest=<pack>.<vehicle>[@x,z,yaw];...}. It places each listed Immersive Vehicles item through
 * the item's own placement code (exactly what a player's right-click does), so no vehicle is created by any
 * other path. With {@code -Dhna.vehicledrive=true} the first vehicle is then driven through Immersive Vehicles' own
 * controls (the test player is seated in the driver's seat, the engine is auto-started, then throttle, steering and
 * brake inputs are applied) and its speed and position are logged. It does nothing on normal servers and clients.
 */
@Mod.EventBusSubscriber(modid = HistoricalNationsArsenal.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class DevVehicleTest {
    private static final String SPEC = System.getProperty("hna.vehicletest", "");
    private static int ticks;
    private static boolean done;
    private static final boolean DRIVE = Boolean.getBoolean("hna.vehicledrive");
    private static int driveTicks;

    private DevVehicleTest() {}

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (SPEC.isBlank() || event.phase != TickEvent.Phase.END) return;
        if (done) {
            if (DRIVE) DevVehicleDrive.tick(event.getServer(), ++driveTicks);
            else if (Boolean.getBoolean("hna.ownertest")) DevVehicleOwnerTest.tick(event.getServer(), ++driveTicks);
            else if (Boolean.getBoolean("hna.reachtest")) DevVehicleReachTest.tick(event.getServer(), ++driveTicks);
            return;
        }
        var players = event.getServer().getPlayerList().getPlayers();
        if (players.isEmpty()) return;
        if (++ticks < 60) return;
        done = true;
        ServerPlayer player = players.get(0);
        ItemStack held = player.getMainHandItem().copy();
        for (String entry : SPEC.split(";")) {
            String[] parts = entry.trim().split("@");
            String id = parts[0];
            double x = 0, z = 6;
            float yaw = 0;
            if (parts.length > 1) {
                String[] p = parts[1].split(",");
                x = Double.parseDouble(p[0]);
                z = Double.parseDouble(p[1]);
                if (p.length > 2) yaw = Float.parseFloat(p[2]);
            }
            Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation("mts", id));
            if (item == null || item == net.minecraft.world.item.Items.AIR) {
                HistoricalNationsArsenal.LOGGER.warn("[HNA vehicle test] item mts:{} is not registered", id);
                continue;
            }
            player.setYRot(yaw - 90f); // MTS places vehicles at player yaw + 90 (ItemVehicle)
            player.setYHeadRot(yaw - 90f);
            ItemStack stack = new ItemStack(item);
            player.setItemInHand(InteractionHand.MAIN_HAND, stack);
            BlockPos ground = BlockPos.containing(x, player.serverLevel().getHeightmapPos(
                    net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, BlockPos.containing(x, 0, z)).getY() - 1, z);
            BlockHitResult hit = new BlockHitResult(Vec3.atCenterOf(ground).add(0, 0.5, 0), Direction.UP, ground, false);
            InteractionResult r = stack.useOn(new UseOnContext(player, InteractionHand.MAIN_HAND, hit));
            HistoricalNationsArsenal.LOGGER.info("[HNA vehicle test] placed mts:{} at {} yaw {} -> {}", id, ground, yaw, r);
        }
        player.setItemInHand(InteractionHand.MAIN_HAND, held);
    }
}
