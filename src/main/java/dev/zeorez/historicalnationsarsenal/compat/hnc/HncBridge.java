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

    private static volatile boolean warned;
    private static <T> Optional<T> fail(Throwable e) {
        if (!warned) {
            warned = true;
            HistoricalNationsArsenal.LOGGER.error("[HNA] Historical Nations Core call failed; treating as unavailable for this request", e);
        }
        return Optional.empty();
    }
}
