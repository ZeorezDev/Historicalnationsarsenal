package dev.zeorez.historicalnationsarsenal.naval;

import com.mojang.brigadier.arguments.FloatArgumentType;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.RegisterCommandsEvent;

import java.util.Comparator;
import java.util.Optional;

/** /hna naval: status of the nearest vessel for everyone, operator maintenance for admins. Gameplay itself is GUI and station based. */
public final class NavalCommands {
    private NavalCommands() {}

    public static void register(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("hna").then(Commands.literal("naval")
                .then(Commands.literal("info").executes(NavalCommands::info))
                .then(Commands.literal("list").requires(s -> s.hasPermission(2)).executes(NavalCommands::list))
                .then(Commands.literal("refuel").requires(s -> s.hasPermission(2)).executes(c -> nearest(c).map(v -> {
                    v.setFuelForAdmin((float) v.spec().fuelCapacity());
                    c.getSource().sendSuccess(() -> Component.translatable("naval.historical_nations_arsenal.cmd.refuelled"), true);
                    return 1;
                }).orElse(0)))
                .then(Commands.literal("repair").requires(s -> s.hasPermission(2)).executes(c -> nearest(c).map(v -> {
                    v.setHealthForAdmin((float) v.spec().health());
                    c.getSource().sendSuccess(() -> Component.translatable("naval.historical_nations_arsenal.cmd.repaired"), true);
                    return 1;
                }).orElse(0)))
                .then(Commands.literal("damage").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("points", FloatArgumentType.floatArg(0)).executes(c -> nearest(c).map(v -> {
                            v.damageHull(FloatArgumentType.getFloat(c, "points"));
                            return 1;
                        }).orElse(0))))
                .then(Commands.literal("remove").requires(s -> s.hasPermission(2)).executes(c -> nearest(c).map(v -> {
                    boolean ok = v.dismantle(c.getSource().getLevel());
                    c.getSource().sendSuccess(() -> Component.translatable(ok ? "naval.historical_nations_arsenal.cmd.removed" : "naval.historical_nations_arsenal.cmd.occupied"), true);
                    return ok ? 1 : 0;
                }).orElse(0)))));
    }

    static Optional<NavalVessel> nearest(CommandContext<CommandSourceStack> c) {
        var src = c.getSource();
        var at = src.getPosition();
        var found = DeckPhysics.vessels(src.getLevel()).stream().filter(v -> !v.isRemoved() && v.spec() != null)
                .filter(v -> v.position().distanceToSqr(at) < Math.pow(v.spec().halfDiagonal() + 24, 2))
                .min(Comparator.comparingDouble(v -> v.position().distanceToSqr(at)));
        if (found.isEmpty()) src.sendFailure(Component.translatable("naval.historical_nations_arsenal.cmd.none"));
        return found;
    }

    private static int info(CommandContext<CommandSourceStack> c) {
        ServerPlayer p = c.getSource().getPlayer();
        return nearest(c).map(v -> {
            if (p != null) c.getSource().sendSuccess(() -> v.status(p), false);
            return 1;
        }).orElse(0);
    }

    private static int list(CommandContext<CommandSourceStack> c) {
        var src = c.getSource();
        var all = DeckPhysics.vessels(src.getLevel());
        src.sendSuccess(() -> Component.translatable("naval.historical_nations_arsenal.cmd.list", all.size()), false);
        for (NavalVessel v : all) if (v.spec() != null)
            src.sendSuccess(() -> Component.literal(String.format(java.util.Locale.ROOT, " - %s @ %.0f %.1f %.0f  hp %.0f  fuel %.0f",
                    v.spec().id(), v.getX(), v.getY(), v.getZ(), v.health(), v.fuel())), false);
        return all.size();
    }
}
