package dev.zeorez.historicalnationsarsenal.network;

import dev.zeorez.historicalnationsarsenal.technology.*;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import net.minecraft.server.MinecraftServer;
import java.time.LocalDate;
import java.util.*;
import com.google.gson.Gson;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import java.util.function.Supplier;

public record TechSnapshot(UUID nation, String name, String date, String currency, boolean leader,
                           Map<String, Technology.Access> rights, Set<String> imports,
                           List<HncBridge.NationRef> partners, List<License> contracts, String result) {
    private static final Gson JSON = new Gson();

    public static void send(ServerPlayer p, String result) {
        var s = p.server;
        var ref = HncBridge.playerNation(s, p.getUUID());
        UUID id = ref.map(HncBridge.NationRef::id).orElse(null);
        LocalDate date = HncBridge.historicalDate(s).orElse(null);
        boolean leader = id != null && date != null && HncBridge.isNationLeader(s, id, p.getUUID());
        String profile = id == null ? "" : ProfileService.current(s, id).orElse("");
        var contracts = id == null || date == null ? List.<License>of() : LicenseBook.get(s).visible(id, date.toEpochDay());
        Set<String> licensed = new HashSet<>(), imports = new HashSet<>();
        for (var l : contracts) if (l.buyer().equals(id) && l.live(date.toEpochDay())) licensed.add(l.item());
        Map<String, Technology.Access> rights = new HashMap<>();
        for (var d : ContentRegistry.catalog().sorted()) {
            if (!d.category().itemBacked() || d.retired()) continue;
            rights.put(d.id(), Technology.decide(d, date, HnaConfig.ENFORCE_AVAILABILITY.get(), profile, licensed.contains(d.id())));
            var item = HnaItems.all().get(d.id());
            if (id != null && (dev.zeorez.historicalnationsarsenal.country.Commonwealth.PROFILES.contains(d.country())
                    ? Technology.decide(d, date, false, profile, false) == Technology.Access.UNLICENSED
                    : !profile.equals(d.country())) && item != null
                    && p.getInventory().hasAnyMatching(stack -> stack.is(item.get()))) imports.add(d.id());
        }
        var partners = leader ? HncBridge.nations(s).stream().filter(n -> !n.id().equals(id)).limit(256).toList()
                : List.<HncBridge.NationRef>of();
        String currency = partners.stream().map(n -> HncBridge.terms(s, id, n.id()))
                .filter(c -> c != null && !c.isBlank()).findFirst().orElse("");
        HnaNetwork.sendTo(p, new TechSnapshot(id, ref.map(HncBridge.NationRef::name).orElse(""),
                date == null ? "" : date.toString(), currency, leader, rights, imports, partners, contracts, result));
    }
    public void encode(FriendlyByteBuf b) { b.writeUtf(JSON.toJson(this), 131072); }
    public static TechSnapshot decode(FriendlyByteBuf b) { return JSON.fromJson(b.readUtf(131072), TechSnapshot.class); }
    public void handle(Supplier<NetworkEvent.Context> ctx) {
        ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                () -> () -> dev.zeorez.historicalnationsarsenal.client.ClientPacketHandler.technology(this)));
        ctx.get().setPacketHandled(true);
    }
}
