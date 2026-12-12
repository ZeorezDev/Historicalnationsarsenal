package dev.zeorez.historicalnationsarsenal.country;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.Optional;
import java.util.UUID;

/**
 * Server-authoritative selection of a nation's historical equipment profile. Authority is always
 * re-derived from HNC at request time. Selecting a profile grants no items and changes nothing
 * about the nation itself (government, ideology, borders, flag).
 */
public final class ProfileService {
    private ProfileService() {}

    public sealed interface Result permits Ok, Denied {}
    public record Ok(HncBridge.NationRef nation, String profile) implements Result {}
    public record Denied(Component reason) implements Result {}

    /** Player-facing feedback for a selection result. */
    public static Component describe(Result result) {
        if (result instanceof Ok ok)
            return Component.translatable("hna.profile.selected", ok.nation().name(),
                    Component.translatable("hna.country." + ok.profile())).withStyle(ChatFormatting.GREEN);
        return ((Denied) result).reason().copy().withStyle(ChatFormatting.RED);
    }

    public static boolean canManage(MinecraftServer server, UUID nation, UUID actor) {
        if (HncBridge.isNationLeader(server, nation, actor)) return true;
        return HnaConfig.ALLOW_HIGH_COMMAND.get() && HncBridge.isHighCommand(server, nation, actor);
    }

    public static Optional<String> current(MinecraftServer server, UUID nation) {
        return NationEquipmentProfiles.get(server).get(nation).map(NationEquipmentProfiles.Entry::profile);
    }

    /** A player selects the profile of the HNC nation they are a citizen of. */
    public static Result select(ServerPlayer player, String profileId) {
        MinecraftServer server = player.server;
        if (!HncBridge.available()) return new Denied(Component.translatable("hna.profile.no_hnc"));
        Optional<HncBridge.NationRef> nation = HncBridge.playerNation(server, player.getUUID());
        if (nation.isEmpty()) return new Denied(Component.translatable("hna.profile.no_nation"));
        if (!canManage(server, nation.get().id(), player.getUUID())) return new Denied(Component.translatable("hna.profile.not_authorized"));
        return apply(server, nation.get(), profileId, player.getUUID(), false);
    }

    /** Operator override for any nation (permission level 3, if enabled in the server config). */
    public static Result adminSet(MinecraftServer server, UUID nationId, String profileId, UUID actor) {
        if (!HnaConfig.ALLOW_OPERATOR_OVERRIDE.get()) return new Denied(Component.translatable("hna.profile.override_disabled"));
        Optional<HncBridge.NationRef> nation = HncBridge.nation(server, nationId);
        if (nation.isEmpty()) return new Denied(Component.translatable("hna.profile.unknown_nation"));
        return apply(server, nation.get(), profileId, actor, true);
    }

    private static Result apply(MinecraftServer server, HncBridge.NationRef nation, String profileId, UUID actor, boolean override) {
        if (ContentRegistry.catalog().country(profileId).isEmpty())
            return new Denied(Component.translatable("hna.profile.unknown", profileId));
        NationEquipmentProfiles data = NationEquipmentProfiles.get(server);
        var existing = data.get(nation.id());
        if (existing.isPresent() && existing.get().profile().equals(profileId))
            return new Denied(Component.translatable("hna.profile.already", Component.translatable("hna.country." + profileId)));
        int cooldown = HnaConfig.PROFILE_CHANGE_COOLDOWN_MINUTES.get();
        if (!override && cooldown > 0 && existing.isPresent()) {
            long wait = existing.get().setAtMillis() + cooldown * 60_000L - System.currentTimeMillis();
            if (wait > 0) return new Denied(Component.translatable("hna.profile.cooldown", (wait + 59_999) / 60_000));
        }
        data.set(nation.id(), profileId, actor, HistoricalDates.today(server).toString());
        HistoricalNationsArsenal.LOGGER.info("[HNA] Nation {} ({}) equipment profile -> {} by {}{}",
                nation.name(), nation.id(), profileId, actor, override ? " (operator override)" : "");
        return new Ok(nation, profileId);
    }
}
