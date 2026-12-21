package dev.zeorez.historicalnationsarsenal.compat.hnc;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.fml.ModList;

import java.time.LocalDate;
import java.util.Optional;
import java.util.UUID;

/**
 * The only entry point to Historical Nations Core. HNC classes are referenced solely from
 * {@link HncBridgeImpl}, which is loaded only when HNC is installed; any linkage failure from a
 * future incompatible HNC disables the bridge instead of crashing the server. Without HNC every
 * authority check fails closed: no nation exists, so no profile can be selected by players.
 */
public final class HncBridge {
    private HncBridge() {}

    public static final String MODID = "historical_nations";

    public record NationRef(UUID id, String name) {}

    private static volatile Boolean available;

    public static boolean available() {
        Boolean a = available;
        if (a == null) {
            boolean ok = false;
            if (ModList.get() != null && ModList.get().isLoaded(MODID)) {
                try { ok = HncBridgeImpl.probe(); }
                catch (LinkageError | ReflectiveOperationException | RuntimeException e) {
                    HistoricalNationsArsenal.LOGGER.error("[HNA] Historical Nations Core is installed but its API is incompatible: {}", e.toString());
                }
            }
            available = a = ok;
        }
        return a;
    }

    /**
     * Adds rows to HNC's nation information ({@code /n info}). Each row is {key, value}: the label is the translation
     * {@code hn.panel.<key>}, a value starting with {@code @} is translated the same way. Needs an HNC with
     * NationInfoRegistry; older versions are skipped. Returns whether the hook was installed.
     */
    public static boolean registerNationInfo(java.util.function.BiFunction<MinecraftServer, UUID, java.util.List<String[]>> provider) {
        if (!available()) return false;
        try { return HncBridgeImpl.registerNationInfo(provider); }
        catch (LinkageError | RuntimeException e) {
            HistoricalNationsArsenal.LOGGER.info("[HNA] This Historical Nations Core has no nation-info hook; the navy is not listed in /n info ({})", e.toString());
            return false;
        }
    }

    public static String version() {
        return ModList.get().getModContainerById(MODID).map(c -> c.getModInfo().getVersion().toString()).orElse("-");
    }

    public static Optional<NationRef> playerNation(MinecraftServer server, UUID player) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.playerNation(server, player); } catch (LinkageError | RuntimeException e) { return fail(e); }
    }

    public static Optional<NationRef> nation(MinecraftServer server, UUID nation) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.nation(server, nation); } catch (LinkageError | RuntimeException e) { return fail(e); }
    }

    public static boolean isNationLeader(MinecraftServer server, UUID nation, UUID player) {
        if (!available()) return false;
        try { return HncBridgeImpl.isNationLeader(server, nation, player); } catch (LinkageError | RuntimeException e) { fail(e); return false; }
    }

    /** Head of state, Prime Minister or Minister of Defence, as decided by HNC's MilitaryAuthority. */
    public static boolean isHighCommand(MinecraftServer server, UUID nation, UUID player) {
        if (!available()) return false;
        try { return HncBridgeImpl.isHighCommand(server, nation, player); } catch (LinkageError | RuntimeException e) { fail(e); return false; }
    }

    /** May command the nation's military (high command or an appointed commander). Used by 0.4.0 loadouts. */
    public static boolean canCommandMilitary(MinecraftServer server, UUID nation, UUID player) {
        if (!available()) return false;
        try { return HncBridgeImpl.canCommand(server, nation, player); } catch (LinkageError | RuntimeException e) { fail(e); return false; }
    }

    /**
     * HNC nation an entity serves, as HNC decides it (player citizenship, a soldier's service record, a worker's town,
     * or the owning player's nation for other Recruits units). Empty when HNC is absent or the entity is stateless.
     */
    public static Optional<UUID> entityNation(net.minecraft.world.entity.LivingEntity e) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.entityNation(e); } catch (LinkageError | RuntimeException ex) { return fail(ex); }
    }

    /** Current date of HNC's historical calendar. HNC owns the only calendar; this mod never keeps one. */
    public static Optional<LocalDate> historicalDate(MinecraftServer server) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.historicalDate(server); } catch (LinkageError | RuntimeException e) { return fail(e); }
    }

    public static java.util.List<NationRef> nations(MinecraftServer server) {
        if (available()) try { return HncBridgeImpl.nations(server); }
        catch (LinkageError | RuntimeException e) { fail(e); }
        return java.util.List.of();
    }

    public static String terms(MinecraftServer server, UUID seller, UUID buyer) {
        if (available()) try { return HncBridgeImpl.terms(server, seller, buyer); }
        catch (LinkageError | RuntimeException e) { fail(e); }
        return "";
    }

    public static boolean pay(MinecraftServer server, UUID actor, dev.zeorez.historicalnationsarsenal.technology.License deal) {
        if (!available() || !isNationLeader(server, deal.buyer(), actor)) throw new IllegalStateException();
        return HncBridgeImpl.pay(server, actor, deal);
    }

    /** HNC 14.2.1 stores both copies of a transfer in the same registry snapshot.
     * Read only when settling or recovering, and never infer a payment from a balance. */
    public static boolean recorded(MinecraftServer server, dev.zeorez.historicalnationsarsenal.technology.License l)
            throws java.io.IOException {
        if (!available()) return false;
        var root = server.overworld().getDataStorage().readTagFromDisk("historical_nations", 0);
        String suffix = " | NATION/" + l.buyer() + "/" + l.currency() + " -> NATION/" + l.seller()
                + "/" + l.currency() + " | " + l.price() + " | HNA license " + l.id();
        var accounts = root.getCompound("data").getCompound("Economy").getList("Accounts", 10);
        var matches = new java.util.HashSet<UUID>();
        for (int i = 0; i < accounts.size(); i++) {
            var row = accounts.getCompound(i);
            if (!"NATION".equals(row.getString("Kind")) || !l.currency().equals(row.getString("Currency"))) continue;
            UUID id = row.getUUID("Id");
            if (!id.equals(l.buyer()) && !id.equals(l.seller())) continue;
            for (var entry : row.getList("History", 8))
                if (entry.getAsString().endsWith(suffix)) matches.add(id);
        }
        return matches.size() == 2;
    }

    private static volatile boolean warned;
    public record TownRef(UUID id, String name, UUID mayor) {}

    public static Optional<TownRef> playerTown(MinecraftServer server, UUID player) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.playerTown(server, player); } catch (LinkageError | RuntimeException e) { return fail(e); }
    }

    public static Optional<TownRef> town(MinecraftServer server, UUID town) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.town(server, town); } catch (LinkageError | RuntimeException e) { return fail(e); }
    }

    public static Optional<NationRef> townNation(MinecraftServer server, UUID town) {
        if (!available()) return Optional.empty();
        try { return HncBridgeImpl.townNation(server, town); } catch (LinkageError | RuntimeException e) { return fail(e); }
    }

    /** True while HNC records an ongoing war between the two nations (or independent towns). */
    public static boolean atWar(MinecraftServer server, UUID a, UUID b) {
        if (!available() || a == null || b == null || a.equals(b)) return false;
        try { return HncBridgeImpl.atWar(server, a, b); } catch (LinkageError | RuntimeException e) { fail(e); return false; }
    }

    /** Ongoing includes preparation and pauses. Only ACTIVE opponents may take live damage. */
    public static boolean activeEnemies(MinecraftServer server, UUID a, UUID b) {
        if (!available() || a==null || b==null || a.equals(b)) return false;
        try { return HncBridgeImpl.activeEnemies(server,a,b); }
        catch (RuntimeException | LinkageError e) { fail(e); return false; }
    }

    public static boolean canAssemble(net.minecraft.server.level.ServerLevel level, net.minecraft.core.BlockPos pos, UUID actor) {
        if (!ModList.get().isLoaded(MODID)) return true;
        if (!available()) return false;
        try { return HncBridgeImpl.canAssemble(level,pos,actor); }
        catch (RuntimeException | LinkageError e) { fail(e); return false; }
    }

    public static boolean combatArea(net.minecraft.server.level.ServerLevel level, net.minecraft.core.BlockPos pos, UUID nation) {
        if (!available() || nation == null) return false;
        try { return HncBridgeImpl.combatArea(level, pos, nation); }
        catch (RuntimeException | LinkageError e) { fail(e); return false; }
    }

    private static <T> Optional<T> fail(Throwable e) {
        if (!warned) {
            warned = true;
            HistoricalNationsArsenal.LOGGER.error("[HNA] Historical Nations Core call failed; treating as unavailable for this request", e);
        }
        return Optional.empty();
    }
}
