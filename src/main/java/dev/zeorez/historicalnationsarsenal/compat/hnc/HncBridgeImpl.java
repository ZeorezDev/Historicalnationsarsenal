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

    static boolean registerNationInfo(java.util.function.BiFunction<MinecraftServer, UUID, java.util.List<String[]>> provider) {
        dev.zeorez.historicalnations.api.NationInfoRegistry.register((server, nation) -> provider.apply(server, nation.id()).stream()
                .map(r -> new dev.zeorez.historicalnations.api.NationInfoRegistry.Field(r[0], r[1])).toList());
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

    static java.util.List<HncBridge.NationRef> nations(MinecraftServer server) {
        return WorldRegistry.get(server).nations().stream().map(HncBridgeImpl::ref)
                .sorted(java.util.Comparator.comparing(HncBridge.NationRef::name)).toList();
    }

    static String terms(MinecraftServer server, UUID seller, UUID buyer) {
        var w = WorldRegistry.get(server);
        if (seller.equals(buyer) || w.getNationById(seller).isEmpty() || w.getNationById(buyer).isEmpty()
                || w.isNationEmbargoed(seller, buyer) || w.isNationEmbargoed(buyer, seller)
                || w.wars.findOngoingWarBetween(seller, buyer, false).isPresent()
                || w.wars.findOngoingWarBetween(buyer, seller, false).isPresent()) return "";
        return w.officialNationCurrency(seller);
    }

    static boolean pay(MinecraftServer server, UUID actor, dev.zeorez.historicalnationsarsenal.technology.License deal) {
        var w = WorldRegistry.get(server);
        if (w.isLedgerLocked() || w.nationTreasuryBalance(deal.buyer(), deal.currency()) < deal.price()
                || w.nationTreasuryBalance(deal.seller(), deal.currency()) > Long.MAX_VALUE - deal.price()) return false;
        w.transferFunds(WorldRegistry.AccountKind.NATION, deal.buyer(), WorldRegistry.AccountKind.NATION,
                deal.seller(), deal.price(), deal.currency(), actor.toString(), "HNA license " + deal.id());
        return true;
    }

    static Optional<HncBridge.TownRef> playerTown(MinecraftServer server, UUID player) {
        return HistoricalNationsApi.get(server).getPlayerTown(player).map(t -> new HncBridge.TownRef(t.id(), t.name(), t.mayor()));
    }

    static Optional<HncBridge.TownRef> town(MinecraftServer server, UUID town) {
        return HistoricalNationsApi.get(server).getTownById(town).map(t -> new HncBridge.TownRef(t.id(), t.name(), t.mayor()));
    }

    static Optional<HncBridge.NationRef> townNation(MinecraftServer server, UUID town) {
        return WorldRegistry.get(server).getTownNation(town).map(HncBridgeImpl::ref);
    }

    static boolean activeEnemies(MinecraftServer server, UUID a, UUID b) {
        var book=WorldRegistry.get(server).wars;
        return !book.areAllied(a,b) && book.findOngoingWarBetween(a,b,false)
                .filter(w->w.state==dev.zeorez.historicalnations.war.WarModels.WarState.ACTIVE).isPresent();
    }

    static boolean canAssemble(net.minecraft.server.level.ServerLevel level, net.minecraft.core.BlockPos pos, UUID actor) {
        var data=WorldRegistry.get(level.getServer());
        var dim=level.dimension().location();
        if (dev.zeorez.historicalnations.war.WarProtection.isInsideAnyFlagNoBuildZone(data,dim,pos)
                || dev.zeorez.historicalnations.property.ParcelProtection.effectiveParcelId(level,pos)!=null) return false;
        var land=data.territory(new dev.zeorez.historicalnations.core.Territory.Location(dim,pos.getX()>>4,pos.getZ()>>4));
        if (land!=null) return town(level.getServer(),land.town()).map(t->actor.equals(t.mayor())).orElse(false);
        return xaero.pac.common.server.api.OpenPACServerAPI.get(level.getServer()).getServerClaimsManager()
                .get(dim,pos.getX()>>4,pos.getZ()>>4)==null;
    }

    static boolean combatArea(net.minecraft.server.level.ServerLevel level, net.minecraft.core.BlockPos pos, UUID nation) {
        var server = level.getServer();
        var data = WorldRegistry.get(server);
        var dim = level.dimension().location();
        return dev.zeorez.historicalnations.war.WarService.isWarSystemEnabled(data)
                && dev.zeorez.historicalnations.war.WarSchedule.isWarWindowOpen()
                && data.wars.ongoingWarsOfNation(nation).stream().anyMatch(w->w.state==dev.zeorez.historicalnations.war.WarModels.WarState.ACTIVE)
                && data.territory(new dev.zeorez.historicalnations.core.Territory.Location(dim, pos.getX() >> 4, pos.getZ() >> 4)) == null
                && xaero.pac.common.server.api.OpenPACServerAPI.get(server).getServerClaimsManager()
                    .get(dim, pos.getX() >> 4, pos.getZ() >> 4) == null
                && !dev.zeorez.historicalnations.war.WarProtection.isInsideAnyFlagNoBuildZone(data, dim, pos);
    }

    static boolean atWar(MinecraftServer server, UUID a, UUID b) {
        return WorldRegistry.get(server).wars.findOngoingWarBetween(a, b, false).isPresent();
    }

    private static HncBridge.NationRef ref(Nation n) { return new HncBridge.NationRef(n.id(), n.name()); }
}
