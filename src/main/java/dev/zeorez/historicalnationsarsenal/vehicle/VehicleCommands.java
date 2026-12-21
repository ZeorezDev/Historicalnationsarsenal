package dev.zeorez.historicalnationsarsenal.vehicle;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import dev.zeorez.historicalnationsarsenal.network.OpenVehicleHelpPacket;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership.Entry;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership.Kind;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.fml.ModList;

import java.util.Optional;
import java.util.UUID;
import java.util.function.BiFunction;

/**
 * /hna vehicle ...: ownership of the Immersive Vehicles vehicle the player is sitting in. Seating is the selector,
 * so there is never doubt which vehicle a command means, and only someone allowed in the vehicle can reach it.
 */
public final class VehicleCommands {
    private VehicleCommands() {}

    public record Riding(UUID vehicle, String definition, boolean controller) {}

    public static LiteralArgumentBuilder<CommandSourceStack> node() {
        return Commands.literal("vehicle")
                .then(Commands.literal("help").executes(c -> {
                    HnaNetwork.sendTo(c.getSource().getPlayerOrException(), new OpenVehicleHelpPacket());
                    return 1;
                }))
                .then(Commands.literal("info").executes(VehicleCommands::info))
                .then(Commands.literal("transfer")
                        .then(Commands.literal("player").then(Commands.argument("player", EntityArgument.player())
                                .executes(c -> transfer(c, Kind.PRIVATE))))
                        .then(Commands.literal("town").executes(c -> transfer(c, Kind.MUNICIPAL)))
                        .then(Commands.literal("nation").executes(c -> transfer(c, Kind.STATE))))
                .then(Commands.literal("driver")
                        .then(Commands.literal("add").then(Commands.argument("player", EntityArgument.player())
                                .executes(c -> driver(c, true))))
                        .then(Commands.literal("remove").then(Commands.argument("player", EntityArgument.player())
                                .executes(c -> driver(c, false)))))
                .then(Commands.literal("claim").requires(s -> s.hasPermission(3))
                        .then(Commands.argument("player", EntityArgument.player()).executes(VehicleCommands::claim)));
    }

    /** Set by the aviation addon: the registered aircraft the player sits in, if any. */
    public static volatile java.util.function.Function<ServerPlayer, Optional<Riding>> aircraftRiding;

    static Optional<Riding> riding(ServerPlayer p) {
        if (p.getVehicle() instanceof dev.zeorez.historicalnationsarsenal.naval.NavalVessel v)
            return Optional.of(new Riding(v.getUUID(), v.specId()+"_kit", "helm".equals(v.seatKind(p))));
        var aircraft = aircraftRiding;
        if (aircraft != null) {
            var r = aircraft.apply(p);
            if (r.isPresent()) return r;
        }
        if (!ModList.get().isLoaded("mts")) return Optional.empty();
        return dev.zeorez.historicalnationsarsenal.compat.mts.MtsVehicles.riding(p);
    }

    private static int fail(CommandSourceStack src, String key, Object... args) {
        src.sendFailure(Component.translatable(key, args));
        return 0;
    }

    private static int withVehicle(CommandContext<CommandSourceStack> c, boolean manage,
                                   BiFunction<Riding, Entry, Integer> action) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        var r = riding(p);
        if (r.isEmpty()) return fail(c.getSource(), "hna.vehicle.not_seated");
        var e = VehicleOwnership.get(p.server).entry(r.get().vehicle());
        if (e.isEmpty()) return fail(c.getSource(), "hna.vehicle.unregistered");
        if (manage && !VehicleOwnership.canManage(p.server, e.get(), p.getUUID()) && !op(c.getSource()))
            return fail(c.getSource(), "hna.vehicle.not_manager");
        return action.apply(r.get(), e.get());
    }

    private static boolean op(CommandSourceStack s) {
        return dev.zeorez.historicalnationsarsenal.config.HnaConfig.VEHICLE_OPERATOR_BYPASS.get() && s.hasPermission(3);
    }

    private static int info(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        return withVehicle(c, false, (r, e) -> {
            var server = p.server;
            c.getSource().sendSuccess(() -> Component.translatable("hna.vehicle.info",
                    Component.translatable("hna.vehicle.kind." + e.kind().name().toLowerCase(java.util.Locale.ROOT)),
                    VehicleOwnership.ownerName(server, e), e.drivers().size()), false);
            boolean use = VehicleOwnership.canUse(server, e, p.getUUID());
            c.getSource().sendSuccess(() -> Component.translatable(use ? "hna.vehicle.you_may_drive" : "hna.vehicle.you_may_not_drive")
                    .withStyle(use ? ChatFormatting.GREEN : ChatFormatting.GRAY), false);
            return 1;
        });
    }

    private static int transfer(CommandContext<CommandSourceStack> c, Kind kind) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        ServerPlayer target = kind == Kind.PRIVATE ? EntityArgument.getPlayer(c, "player") : null;
        return withVehicle(c, true, (r, e) -> {
            var server = p.server;
            UUID owner;
            switch (kind) {
                case PRIVATE -> owner = target.getUUID();
                case MUNICIPAL -> {
                    var town = HncBridge.playerTown(server, p.getUUID());
                    if (town.isEmpty() || !p.getUUID().equals(town.get().mayor())) return fail(c.getSource(), "hna.vehicle.need_mayor");
                    owner = town.get().id();
                }
                default -> {
                    var nation = HncBridge.playerNation(server, p.getUUID());
                    if (nation.isEmpty() || !(HncBridge.isNationLeader(server, nation.get().id(), p.getUUID())
                            || HncBridge.isHighCommand(server, nation.get().id(), p.getUUID())))
                        return fail(c.getSource(), "hna.vehicle.need_leader");
                    owner = nation.get().id();
                }
            }
            Entry next = e.withOwner(kind, owner);
            VehicleOwnership.get(server).put(r.vehicle(), next);
            String name = VehicleOwnership.ownerName(server, next);
            c.getSource().sendSuccess(() -> Component.translatable("hna.vehicle.transferred", name), true);
            if (target != null && target != p) target.sendSystemMessage(Component.translatable("hna.vehicle.received", p.getDisplayName()));
            return 1;
        });
    }

    private static int driver(CommandContext<CommandSourceStack> c, boolean add) throws CommandSyntaxException {
        ServerPlayer target = EntityArgument.getPlayer(c, "player");
        return withVehicle(c, true, (r, e) -> {
            if (add && e.drivers().size() >= VehicleOwnership.MAX_DRIVERS && !e.drivers().contains(target.getUUID()))
                return fail(c.getSource(), "hna.vehicle.too_many_drivers", VehicleOwnership.MAX_DRIVERS);
            var drivers = new java.util.LinkedHashSet<>(e.drivers());
            boolean changed = add ? drivers.add(target.getUUID()) : drivers.remove(target.getUUID());
            VehicleOwnership.get(target.server).put(r.vehicle(), new Entry(e.kind(), e.owner(), drivers, e.vehicle(), e.registered()));
            c.getSource().sendSuccess(() -> Component.translatable(add ? "hna.vehicle.driver_added" : "hna.vehicle.driver_removed",
                    target.getDisplayName()), true);
            return changed ? 1 : 0;
        });
    }

    private static int claim(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        ServerPlayer target = EntityArgument.getPlayer(c, "player");
        var r = riding(p);
        if (r.isEmpty()) return fail(c.getSource(), "hna.vehicle.not_seated");
        var reg = VehicleOwnership.get(p.server);
        Entry prev = reg.entry(r.get().vehicle()).orElse(null);
        reg.put(r.get().vehicle(), new Entry(Kind.PRIVATE, target.getUUID(), new java.util.LinkedHashSet<>(), r.get().definition(),
                prev == null ? p.server.overworld().getGameTime() : prev.registered()));
        c.getSource().sendSuccess(() -> Component.translatable("hna.vehicle.transferred", target.getDisplayName()), true);
        return 1;
    }
}
