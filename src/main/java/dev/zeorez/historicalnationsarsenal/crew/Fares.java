package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import java.util.UUID;

public final class Fares {
    public static boolean offer(NavalVessel v, ServerPlayer p) {
        return offer(v.getUUID(), p);
    }

    public static boolean offer(UUID vehicleId, ServerPlayer p) {
        var trip = Fleet.get(p.server).trips.get(vehicleId);
        if (trip == null || trip.fare <= 0 || trip.actor.equals(p.getUUID())) return false;
        var owner = VehicleOwnership.get(p.server).entry(vehicleId).orElse(null);
        if (owner != null && VehicleOwnership.canManage(p.server, owner, p.getUUID())) return false;
        String cur = currency(p.server, owner);
        p.displayClientMessage(Component.translatable("hna.crew.ticket", trip.name, trip.fare + " " + cur), false);
        return true;
    }

    public static String currency(MinecraftServer server, VehicleOwnership.Entry owner) {
        if (owner == null || !HncBridge.available()) return "TRY";
        try { return LedgerPay.currency(server, owner); }
        catch (RuntimeException | LinkageError e) { return "TRY"; }
    }

    public static boolean buy(Vehicle v, ServerPlayer p, int quoted) {
        if (v == null || !v.hasPassengers()) return false;
        var fleet = Fleet.get(p.server);
        var t = fleet.trips.get(v.id());
        if (t == null || quoted != t.fare || quoted < 0 || p.isPassenger() || p.isSpectator() || !p.isAlive()
                || !v.within(p.position(), 10)) return false;
        var owner = VehicleOwnership.get(p.server).entry(t.vehicle).orElse(null);
        if (owner == null || !VehicleOwnership.canManage(p.server, owner, t.actor)) return false;
        boolean free = quoted == 0 || t.actor.equals(p.getUUID()) || VehicleOwnership.canManage(p.server, owner, p.getUUID());
        if (!free && !HncBridge.available()) return false;
        String cur = currency(p.server, owner);
        try {
            if (!free && !LedgerPay.canPay(p, owner, quoted, cur)) return false;
        } catch (RuntimeException | LinkageError e) {
            return false;
        }
        if (!v.boardPassenger(p)) return false;
        if (free) return true;
        UUID tx = UUID.randomUUID();
        try {
            LedgerPay.pay(p, owner, quoted, cur, tx);
        } catch (RuntimeException | LinkageError error) {
            v.ejectPassenger(p);
            return false;
        }
        t.ledger.addLast(tx + " " + cur + " " + quoted + " " + p.getUUID());
        if (t.ledger.size() > 12) t.ledger.removeFirst();
        fleet.setDirty();
        return true;
    }

    private static final class LedgerPay {
        static String currency(MinecraftServer server, VehicleOwnership.Entry owner) {
            var w = dev.zeorez.historicalnations.core.WorldRegistry.get(server);
            String c = switch (owner.kind()) {
                case MUNICIPAL -> w.officialTownCurrency(owner.owner());
                case STATE -> {
                    String nc = w.officialNationCurrency(owner.owner());
                    if (nc != null && !nc.isBlank()) yield nc;
                    yield w.getNationTowns(owner.owner()).stream().map(t -> w.officialTownCurrency(t.id()))
                            .filter(s -> s != null && !s.isBlank()).findFirst().orElse(null);
                }
                case PRIVATE -> HncBridge.playerNation(server, owner.owner()).map(n -> w.officialNationCurrency(n.id()))
                        .or(() -> HncBridge.playerTown(server, owner.owner()).map(t -> w.officialTownCurrency(t.id())))
                        .orElse(w.resolveCurrencyCode(null));
            };
            return c == null || c.isBlank() ? w.resolveCurrencyCode("TRY") : c;
        }

        static boolean canPay(ServerPlayer p, VehicleOwnership.Entry owner, long amount, String cur) {
            var w = dev.zeorez.historicalnations.core.WorldRegistry.get(p.server);
            if (w.isLedgerLocked() || !w.isRegisteredCurrency(cur) || w.playerWalletBalance(p.getUUID(), cur) < amount) return false;
            var api = dev.zeorez.historicalnations.api.EconomyApi.get(p.server);
            long dst = switch (owner.kind()) {
                case PRIVATE -> w.playerWalletBalance(owner.owner(), cur);
                case MUNICIPAL -> api.getTownBalance(owner.owner(), cur);
                case STATE -> w.nationTreasuryBalance(owner.owner(), cur);
            };
            return dst <= Long.MAX_VALUE - amount;
        }

        static void pay(ServerPlayer p, VehicleOwnership.Entry owner, long amount, String cur, UUID tx) {
            var w = dev.zeorez.historicalnations.core.WorldRegistry.get(p.server);
            var dstKind = switch (owner.kind()) {
                case PRIVATE -> dev.zeorez.historicalnations.core.WorldRegistry.AccountKind.PLAYER;
                case MUNICIPAL -> dev.zeorez.historicalnations.core.WorldRegistry.AccountKind.TOWN;
                case STATE -> dev.zeorez.historicalnations.core.WorldRegistry.AccountKind.NATION;
            };
            w.transferFunds(dev.zeorez.historicalnations.core.WorldRegistry.AccountKind.PLAYER, p.getUUID(),
                    dstKind, owner.owner(), amount, cur, p.getUUID().toString(), "HNA ticket " + tx);
        }
    }
}
