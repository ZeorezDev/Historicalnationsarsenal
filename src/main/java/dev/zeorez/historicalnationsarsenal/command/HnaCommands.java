package dev.zeorez.historicalnationsarsenal.command;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus;
import dev.zeorez.historicalnationsarsenal.compat.aircraft.AircraftCompat;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.compat.recruits.RecruitsCompat;
import dev.zeorez.historicalnationsarsenal.compat.vehicles.VehicleCompat;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.country.CountryProfile;
import dev.zeorez.historicalnationsarsenal.country.HistoricalDates;
import dev.zeorez.historicalnationsarsenal.country.NationEquipmentProfiles;
import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import dev.zeorez.historicalnationsarsenal.network.OpenProfileScreenPacket;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.UuidArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.RegisterCommandsEvent;

import java.time.LocalDate;
import java.util.List;
import java.util.UUID;

/** {@code /hna}: equipment profiles, the historical catalog, integration status and validation. */
public final class HnaCommands {
    private HnaCommands() {}

    private static final SuggestionProvider<CommandSourceStack> PROFILES = (c, b) ->
            SharedSuggestionProvider.suggest(ContentRegistry.catalog().countries().keySet(), b);
    private static final SuggestionProvider<CommandSourceStack> IDS = (c, b) ->
            SharedSuggestionProvider.suggest(ContentRegistry.catalog().definitions().keySet(), b);
    private static final SuggestionProvider<CommandSourceStack> CATEGORIES = (c, b) ->
            SharedSuggestionProvider.suggest(java.util.Arrays.stream(ContentCategory.values()).map(ContentCategory::id), b);

    public static void register(RegisterCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> d = event.getDispatcher();
        d.register(Commands.literal("hna")
                .then(Commands.literal("production").executes(c -> {
                    new dev.zeorez.historicalnationsarsenal.network.ProductionRequest(
                            dev.zeorez.historicalnationsarsenal.network.ProductionRequest.HERE).open(c.getSource().getPlayerOrException());
                    return 1;
                }))
                .then(Commands.literal("technology").executes(c -> {
                    dev.zeorez.historicalnationsarsenal.network.TechSnapshot.send(c.getSource().getPlayerOrException(), "");
                    return 1;
                }))
                .then(Commands.literal("profile")
                        .executes(HnaCommands::openScreen)
                        .then(Commands.literal("list").executes(HnaCommands::listProfiles))
                        .then(Commands.literal("info").executes(HnaCommands::profileInfo))
                        .then(Commands.literal("select").then(Commands.argument("profile", StringArgumentType.word())
                                .suggests(PROFILES).executes(HnaCommands::selectProfile)))
                        .then(Commands.literal("admin_set").requires(s -> s.hasPermission(3))
                                .then(Commands.argument("nation", UuidArgument.uuid())
                                        .then(Commands.argument("profile", StringArgumentType.word())
                                                .suggests(PROFILES).executes(HnaCommands::adminSet))))
                        .then(Commands.literal("history").requires(s -> s.hasPermission(2)).executes(HnaCommands::history)))
                .then(Commands.literal("catalog")
                        .executes(c -> catalog(c, null))
                        .then(Commands.argument("category", StringArgumentType.word()).suggests(CATEGORIES)
                                .executes(c -> catalog(c, StringArgumentType.getString(c, "category")))))
                .then(Commands.literal("item").then(Commands.argument("id", StringArgumentType.word())
                        .suggests(IDS).executes(HnaCommands::item)))
                .then(LoadoutCommands.node())
                .then(Commands.literal("date").executes(HnaCommands::date))
                .then(dev.zeorez.historicalnationsarsenal.vehicle.VehicleCommands.node())
                .then(Commands.literal("compat").executes(HnaCommands::compat))
                .then(Commands.literal("validate").requires(s -> s.hasPermission(2)).executes(HnaCommands::validate)));
    }

    private static int openScreen(CommandContext<CommandSourceStack> c) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        HnaNetwork.sendTo(p, OpenProfileScreenPacket.forPlayer(p));
        return 1;
    }

    private static int listProfiles(CommandContext<CommandSourceStack> c) {
        var src = c.getSource();
        src.sendSuccess(() -> Component.translatable("hna.cmd.profiles.header").withStyle(ChatFormatting.GOLD), false);
        for (CountryProfile p : ContentRegistry.catalog().countries().values()) {
            long items = ContentRegistry.catalog().definitions().values().stream().filter(d -> d.country().equals(p.id())).count();
            src.sendSuccess(() -> Component.literal(" - " + p.id() + ": ").append(Component.translatable(p.translationKey()))
                    .append(Component.translatable("hna.cmd.profiles.entry", p.periods().size(), items).withStyle(ChatFormatting.GRAY)), false);
        }
        return 1;
    }

    private static int profileInfo(CommandContext<CommandSourceStack> c) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        var nation = HncBridge.playerNation(p.server, p.getUUID());
        if (nation.isEmpty()) {
            c.getSource().sendFailure(Component.translatable(HncBridge.available() ? "hna.profile.no_nation" : "hna.profile.no_hnc"));
            return 0;
        }
        String current = ProfileService.current(p.server, nation.get().id()).orElse("");
        Component profile = current.isEmpty() ? Component.translatable("hna.screen.profile.none") : Component.translatable("hna.country." + current);
        boolean can = ProfileService.canManage(p.server, nation.get().id(), p.getUUID());
        c.getSource().sendSuccess(() -> Component.translatable("hna.cmd.profile.info", nation.get().name(), profile,
                Component.translatable(can ? "hna.cmd.yes" : "hna.cmd.no")), false);
        return 1;
    }

    private static int selectProfile(CommandContext<CommandSourceStack> c) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        var result = ProfileService.select(p, StringArgumentType.getString(c, "profile"));
        c.getSource().sendSystemMessage(ProfileService.describe(result));
        return result instanceof ProfileService.Ok ? 1 : 0;
    }

    private static int adminSet(CommandContext<CommandSourceStack> c) {
        UUID nation = UuidArgument.getUuid(c, "nation");
        UUID actor = c.getSource().getEntity() == null ? null : c.getSource().getEntity().getUUID();
        var result = ProfileService.adminSet(c.getSource().getServer(), nation, StringArgumentType.getString(c, "profile"), actor);
        c.getSource().sendSystemMessage(ProfileService.describe(result));
        return result instanceof ProfileService.Ok ? 1 : 0;
    }

    private static int history(CommandContext<CommandSourceStack> c) {
        var server = c.getSource().getServer();
        List<NationEquipmentProfiles.AuditEntry> log = NationEquipmentProfiles.get(server).audit();
        c.getSource().sendSuccess(() -> Component.translatable("hna.cmd.history.header", log.size()).withStyle(ChatFormatting.GOLD), false);
        for (var a : log.subList(0, Math.min(10, log.size()))) {
            String name = HncBridge.nation(server, a.nation()).map(HncBridge.NationRef::name).orElse(a.nation().toString());
            c.getSource().sendSuccess(() -> Component.literal(" " + a.historicalDate() + " " + name + ": "
                    + (a.from().isEmpty() ? "-" : a.from()) + " -> " + a.to()), false);
        }
        return 1;
    }

    private static int catalog(CommandContext<CommandSourceStack> c, String categoryId) {
        var src = c.getSource();
        ContentCategory filter = null;
        if (categoryId != null) {
            filter = ContentCategory.byId(categoryId).orElse(null);
            if (filter == null) { src.sendFailure(Component.translatable("hna.cmd.catalog.bad_category", categoryId)); return 0; }
        }
        ContentCategory f = filter;
        var defs = ContentRegistry.catalog().sorted().stream().filter(d -> f == null || d.category() == f).toList();
        src.sendSuccess(() -> Component.translatable("hna.cmd.catalog.header", defs.size()).withStyle(ChatFormatting.GOLD), false);
        if (defs.isEmpty()) src.sendSuccess(() -> Component.translatable("hna.cmd.catalog.empty").withStyle(ChatFormatting.GRAY), false);
        LocalDate today = HistoricalDates.today(src.getServer());
        for (ContentDefinition d : defs) {
            boolean avail = d.availability().availableOn(today);
            src.sendSuccess(() -> Component.literal(" " + d.availability().introducedText() + " ")
                    .append(Component.translatable(d.translationKey()).withStyle(avail ? ChatFormatting.WHITE : ChatFormatting.DARK_GRAY))
                    .append(Component.literal(" [" + d.id() + "]").withStyle(ChatFormatting.GRAY)), false);
        }
        return defs.size();
    }

    private static int item(CommandContext<CommandSourceStack> c) {
        String id = StringArgumentType.getString(c, "id");
        var def = ContentRegistry.catalog().get(id);
        if (def.isEmpty()) { c.getSource().sendFailure(Component.translatable("hna.cmd.item.unknown", id)); return 0; }
        ContentDefinition d = def.get();
        var src = c.getSource();
        src.sendSuccess(() -> Component.translatable(d.translationKey()).withStyle(ChatFormatting.GOLD)
                .append(Component.literal(" (" + d.historicalName() + ")").withStyle(ChatFormatting.GRAY)), false);
        src.sendSuccess(() -> Component.translatable("hna.cmd.item.meta", Component.translatable("hna.country." + d.country()),
                Component.translatable(d.category().translationKey()), d.availability().introducedText(),
                String.join(", ", d.availability().periods())), false);
        src.sendSuccess(() -> Component.translatable("hna.cmd.item.registered",
                Component.translatable(HnaItems.all().containsKey(d.id()) ? "hna.cmd.yes" : "hna.cmd.no"), d.status().name()), false);
        for (HistoricalReference r : d.references())
            src.sendSuccess(() -> Component.literal("  • " + r.title() + (r.institution().isEmpty() ? "" : " — " + r.institution()))
                    .withStyle(ChatFormatting.GRAY), false);
        return 1;
    }

    private static int date(CommandContext<CommandSourceStack> c) {
        var server = c.getSource().getServer();
        LocalDate today = HistoricalDates.today(server);
        boolean hnc = HistoricalDates.fromHnc(server);
        c.getSource().sendSuccess(() -> Component.translatable(hnc ? "hna.cmd.date.hnc" : "hna.cmd.date.fallback", today.toString()), false);
        for (CountryProfile p : ContentRegistry.catalog().countries().values()) {
            Component period = p.periodOn(today).<Component>map(x -> Component.translatable(x.translationKey(p.id())))
                    .orElse(Component.translatable("hna.cmd.date.outside"));
            c.getSource().sendSuccess(() -> Component.literal(" ").append(Component.translatable(p.translationKey()))
                    .append(": ").append(period), false);
        }
        return 1;
    }

    private static int compat(CommandContext<CommandSourceStack> c) {
        var src = c.getSource();
        src.sendSuccess(() -> Component.translatable("hna.cmd.compat.header").withStyle(ChatFormatting.GOLD), false);
        IntegrationStatus hnc = new IntegrationStatus(HncBridge.MODID, "hna.compat.role.hnc", HncBridge.available(), HncBridge.version());
        for (IntegrationStatus s : List.of(hnc, RecruitsCompat.recruits(), RecruitsCompat.workers(), AircraftCompat.status(), VehicleCompat.status())) {
            src.sendSuccess(() -> Component.literal(" " + s.modId() + " ")
                    .append(Component.literal(s.loaded() ? s.version() : "-").withStyle(s.loaded() ? ChatFormatting.GREEN : ChatFormatting.DARK_GRAY))
                    .append(Component.literal(" — ").withStyle(ChatFormatting.GRAY))
                    .append(Component.translatable(s.roleKey()).withStyle(ChatFormatting.GRAY)), false);
        }
        return 1;
    }

    private static int validate(CommandContext<CommandSourceStack> c) {
        ContentCatalog cat = ContentRegistry.catalog();
        ValidationReport r = cat.report();
        c.getSource().sendSuccess(() -> Component.translatable("hna.cmd.validate.summary", cat.countries().size(),
                cat.definitions().size(), HnaItems.all().size(), r.errors().size(), r.warnings().size())
                .withStyle(r.ok() ? ChatFormatting.GREEN : ChatFormatting.RED), false);
        r.errors().stream().limit(20).forEach(e -> c.getSource().sendSuccess(() -> Component.literal(" ERROR " + e).withStyle(ChatFormatting.RED), false));
        r.warnings().stream().limit(20).forEach(w -> c.getSource().sendSuccess(() -> Component.literal(" WARN " + w).withStyle(ChatFormatting.YELLOW), false));
        return r.ok() ? 1 : 0;
    }
}
