package dev.zeorez.historicalnationsarsenal.command;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import dev.zeorez.historicalnationsarsenal.compat.recruits.RecruitsCompat;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.country.HistoricalDates;
import dev.zeorez.historicalnationsarsenal.loadout.Loadout;
import dev.zeorez.historicalnationsarsenal.loadout.LoadoutService;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.List;
import java.util.UUID;

/** {@code /hna loadout list|info|apply}: equip the Recruits soldier you are looking at (or its whole group). */
final class LoadoutCommands {
    private LoadoutCommands() {}

    private static final SuggestionProvider<CommandSourceStack> LOADOUTS = (c, b) ->
            SharedSuggestionProvider.suggest(Loadout.all().stream().map(Loadout::id), b);

    static LiteralArgumentBuilder<CommandSourceStack> node() {
        return Commands.literal("loadout")
                .then(Commands.literal("list").executes(LoadoutCommands::list))
                .then(Commands.literal("info").then(Commands.argument("loadout", StringArgumentType.word()).suggests(LOADOUTS)
                        .executes(LoadoutCommands::info)))
                .then(Commands.literal("apply").then(Commands.argument("loadout", StringArgumentType.word()).suggests(LOADOUTS)
                        .executes(c -> apply(c, false))
                        .then(Commands.literal("group").executes(c -> apply(c, true)))));
    }

    private static int list(CommandContext<CommandSourceStack> c) {
        var src = c.getSource();
        var today = HistoricalDates.today(src.getServer());
        src.sendSuccess(() -> Component.translatable("hna.cmd.loadout.header", today.toString()).withStyle(ChatFormatting.GOLD), false);
        for (Loadout l : Loadout.all()) {
            boolean now = l.definition().availability().availableOn(today);
            src.sendSuccess(() -> Component.literal(" " + l.id() + " ").withStyle(now ? ChatFormatting.GREEN : ChatFormatting.DARK_GRAY)
                    .append(Component.translatable(l.nameKey()).withStyle(ChatFormatting.WHITE))
                    .append(Component.literal(" (" + l.definition().availability().introduced().getYear() + ", ").withStyle(ChatFormatting.GRAY))
                    .append(Component.translatable("hna.loadout.role." + l.role()).withStyle(ChatFormatting.GRAY))
                    .append(Component.literal(")").withStyle(ChatFormatting.GRAY)), false);
        }
        return Loadout.all().size();
    }

    private static int info(CommandContext<CommandSourceStack> c) {
        var src = c.getSource();
        Loadout l = Loadout.byId(StringArgumentType.getString(c, "loadout")).orElse(null);
        if (l == null) { src.sendFailure(Component.translatable("hna.loadout.err.unknown")); return 0; }
        src.sendSuccess(() -> Component.translatable(l.nameKey()).withStyle(ChatFormatting.GOLD)
                .append(Component.literal(" — ").withStyle(ChatFormatting.GRAY))
                .append(Component.translatable("hna.loadout.role." + l.role())), false);
        src.sendSuccess(() -> Component.translatable("hna.loadout." + l.id() + ".desc").withStyle(ChatFormatting.GRAY), false);
        for (var e : l.slots().entrySet())
            src.sendSuccess(() -> Component.literal(" " + e.getKey().getName() + ": ").withStyle(ChatFormatting.GRAY).append(name(e.getValue())), false);
        for (var s : l.supplies())
            src.sendSuccess(() -> Component.literal(" + " + s.count() + "x ").withStyle(ChatFormatting.GRAY).append(name(s.id())), false);
        return 1;
    }

    private static Component name(String id) {
        var r = HnaItems.all().get(id);
        return r != null && r.isPresent() ? r.get().getDescription().copy().withStyle(ChatFormatting.WHITE) : Component.literal(id);
    }

    private static int apply(CommandContext<CommandSourceStack> c, boolean group) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        Loadout l = Loadout.byId(StringArgumentType.getString(c, "loadout")).orElse(null);
        if (l == null) { p.sendSystemMessage(Component.translatable("hna.loadout.err.unknown").withStyle(ChatFormatting.RED)); return 0; }
        if (!RecruitsCompat.present()) { p.sendSystemMessage(Component.translatable("hna.loadout.err.no_recruits").withStyle(ChatFormatting.RED)); return 0; }
        LivingEntity target = lookedAtSoldier(p);
        if (target == null) { p.sendSystemMessage(Component.translatable("hna.loadout.err.look").withStyle(ChatFormatting.RED)); return 0; }
        List<LivingEntity> soldiers = List.of(target);
        if (group) {
            UUID g = RecruitsCompat.group(target).orElse(null);
            if (g == null) { p.sendSystemMessage(Component.translatable("hna.loadout.err.no_group").withStyle(ChatFormatting.RED)); return 0; }
            int r = HnaConfig.LOADOUT_GROUP_RADIUS.get();
            soldiers = p.serverLevel().getEntitiesOfClass(LivingEntity.class, target.getBoundingBox().inflate(r),
                            e -> RecruitsCompat.isSoldier(e) && g.equals(RecruitsCompat.group(e).orElse(null)))
                    .stream().sorted(Comparator.comparingDouble(e -> e.distanceToSqr(p))).toList();
        }
        int done = 0;
        for (LivingEntity s : soldiers) {
            var out = LoadoutService.apply(p, s, l);
            if (!group || !out.ok()) p.sendSystemMessage(out.message().copy().withStyle(out.ok() ? ChatFormatting.GREEN : ChatFormatting.RED));
            if (out.ok()) done++;
            else if (group) break;                       // out of items or no authority: stop rather than half-equip the rest silently
        }
        if (group) {
            int n = done;
            int total = soldiers.size();
            p.sendSystemMessage(Component.translatable("hna.loadout.group_done", n, total).withStyle(n == total ? ChatFormatting.GREEN : ChatFormatting.YELLOW));
        }
        return done;
    }

    private static LivingEntity lookedAtSoldier(ServerPlayer p) {
        Vec3 eye = p.getEyePosition();
        Vec3 end = eye.add(p.getLookAngle().scale(8));
        var hit = ProjectileUtil.getEntityHitResult(p, eye, end, new AABB(eye, end).inflate(1), e -> e instanceof LivingEntity && RecruitsCompat.isSoldier(e), 64);
        if (hit != null) return (LivingEntity) hit.getEntity();
        // Fallback: the soldier closest to the centre of view within 8 blocks and a narrow cone.
        Vec3 look = p.getLookAngle();
        LivingEntity best = null;
        double bestDot = 0.97;
        for (LivingEntity e : p.serverLevel().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(8), RecruitsCompat::isSoldier)) {
            Vec3 d = e.getBoundingBox().getCenter().subtract(eye);
            if (d.lengthSqr() > 64) continue;
            double dot = d.normalize().dot(look);
            if (dot > bestDot) { bestDot = dot; best = e; }
        }
        if (best == null) dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER.debug("[HNA loadout] no soldier in view of {}", p.getGameProfile().getName());
        return best;
    }
}
