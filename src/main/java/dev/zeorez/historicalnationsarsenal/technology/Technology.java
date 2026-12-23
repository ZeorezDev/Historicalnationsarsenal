package dev.zeorez.historicalnationsarsenal.technology;

import dev.zeorez.historicalnationsarsenal.country.Commonwealth;
import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.country.ProfileService;
import net.minecraft.server.MinecraftServer;
import java.time.LocalDate;
import java.util.*;

/** Rights to manufacture only. No inventory or equipment-use checks belong here. */
public final class Technology {
    private Technology() {}
    public enum Access {
        LOCKED, UNLICENSED, DOMESTIC, LICENSED;
        public boolean allowed() { return this == DOMESTIC || this == LICENSED; }
    }

    public static Access decide(ContentDefinition d, LocalDate date, boolean enforce, String profile, boolean license) {
        if (d == null || d.retired() || !d.category().itemBacked() || date == null
                || "prototype".equals(d.gameplay().getString("production_status", ""))
                || enforce && !d.availability().availableOn(date)) return Access.LOCKED;
        // Lend-Lease imports (0.12.0) belong to the receiving country's catalogue for operational history,
        // but never automatically receive domestic production rights there; only the origin profile or a license permits manufacture.
        if (d.gameplay().getBoolean("imported", false)) {
            String origin = d.gameplay().getString("origin_country", "");
            if (!origin.isEmpty() && origin.equals(profile)) return Access.DOMESTIC;
            return license ? Access.LICENSED : Access.UNLICENSED;
        }
        if (d.country().equals(profile) || Commonwealth.shared(d, profile)
                && d.gameplay().getBoolean("shared_production", false)) return Access.DOMESTIC;
        return license ? Access.LICENSED : Access.UNLICENSED;
    }

    public static Access production(MinecraftServer server, UUID nation, String item) {
        if (!server.isSameThread() || HncBridge.nation(server, nation).isEmpty()) return Access.LOCKED;
        var date = HncBridge.historicalDate(server).orElse(null);
        return decide(ContentRegistry.catalog().definitions().get(item), date, HnaConfig.ENFORCE_AVAILABILITY.get(),
                ProfileService.current(server, nation).orElse(""),
                date != null && LicenseBook.get(server).licensed(nation, item, date.toEpochDay()));
    }
}
