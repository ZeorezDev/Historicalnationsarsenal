package dev.zeorez.historicalnationsarsenal.compat.hnc;

import dev.zeorez.historicalnations.api.HistoricalNationsApi;
import dev.zeorez.historicalnations.api.Nation;
import dev.zeorez.historicalnations.core.WorldRegistry;
import dev.zeorez.historicalnations.military.MilitaryAuthority;
import net.minecraft.server.MinecraftServer;

import java.time.LocalDate;
import java.util.Optional;
import java.util.UUID;

/** Direct HNC calls. Only loaded through {@link HncBridge} after HNC has been detected. */
final class HncBridgeImpl {
    private HncBridgeImpl() {}

    static boolean probe() throws ClassNotFoundException {
        Class.forName("dev.zeorez.historicalnations.api.HistoricalNationsApi");
        Class.forName("dev.zeorez.historicalnations.military.MilitaryAuthority");
        Class.forName("dev.zeorez.historicalnations.chronicle.HistoricalCalendar");
        return true;
    }

    static Optional<HncBridge.NationRef> playerNation(MinecraftServer server, UUID player) {
        return HistoricalNationsApi.get(server).getPlayerNation(player).map(HncBridgeImpl::ref);
    }

    static Optional<HncBridge.NationRef> nation(MinecraftServer server, UUID nation) {
        return HistoricalNationsApi.get(server).getNationById(nation).map(HncBridgeImpl::ref);
    }

    static boolean isNationLeader(MinecraftServer server, UUID nation, UUID player) {
        HistoricalNationsApi api = HistoricalNationsApi.get(server);
        return api.isNationLeader(player) && api.isPlayerCitizenOfNation(player, nation);
    }

    static boolean isHighCommand(MinecraftServer server, UUID nation, UUID player) {
        WorldRegistry w = WorldRegistry.get(server);
        return w.getNationById(nation).map(n -> MilitaryAuthority.isHighCommand(w, n, player)).orElse(false);
    }

    static boolean canCommand(MinecraftServer server, UUID nation, UUID player) {
        WorldRegistry w = WorldRegistry.get(server);
        return w.getNationById(nation).map(n -> MilitaryAuthority.canCommand(w, n, player)).orElse(false);
    }

    static Optional<UUID> entityNation(net.minecraft.world.entity.LivingEntity e) {
        var a = dev.zeorez.historicalnations.military.HncRecruitsNationBridge.affiliation(e);
        return a == null ? Optional.empty() : Optional.ofNullable(a.nation());
    }

    static Optional<LocalDate> historicalDate(MinecraftServer server) {
        var calendar = WorldRegistry.get(server).chronicle.calendar();
        return calendar.isInitialized() ? Optional.of(calendar.currentDate()) : Optional.empty();
    }

    private static HncBridge.NationRef ref(Nation n) { return new HncBridge.NationRef(n.id(), n.name()); }
}
