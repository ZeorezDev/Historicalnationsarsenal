package dev.zeorez.historicalnationsarsenal.technology;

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
                || enforce && !d.availability().availableOn(date)) return Access.LOCKED;
        // Lend-Lease imports (0.12.0, Studebaker US6) belong to the receiving country's catalogue but were never
        // built there: no nation is a domestic producer, so they cannot be made or licensed, only granted.
        if (d.gameplay().getBoolean("imported", false)) return license ? Access.LICENSED : Access.UNLICENSED;
        if (d.country().equals(profile)) return Access.DOMESTIC;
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
