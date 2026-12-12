package dev.zeorez.historicalnationsarsenal.country;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import net.minecraft.server.MinecraftServer;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;

/**
 * Availability queries against the HNC historical calendar (the only calendar on the server).
 * Extension point for the later technology/production version; it gates nothing in 0.1–0.4.
 */
public final class HistoricalDates {
    private HistoricalDates() {}

    public static LocalDate today(MinecraftServer server) {
        return HncBridge.historicalDate(server).orElseGet(HistoricalDates::fallback);
    }

    public static boolean fromHnc(MinecraftServer server) { return HncBridge.historicalDate(server).isPresent(); }

    public static boolean historicallyAvailable(MinecraftServer server, ContentDefinition d) {
        return d.availability().availableOn(today(server));
    }

    private static LocalDate fallback() {
        try { return LocalDate.parse(HnaConfig.FALLBACK_DATE.get()); }
        catch (DateTimeParseException | IllegalStateException e) { return LocalDate.of(1936, 1, 1); }
    }
}
