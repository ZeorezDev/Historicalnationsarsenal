package dev.zeorez.historicalnationsarsenal.compat.aircraft;

import dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus;

/**
 * Compatibility boundary for historical aircraft built on Immersive Aircraft (GPL-3.0, Forge 1.20.1
 * line 1.5.x). This mod will never ship its own flight physics: aircraft content subclasses IA's
 * addon base ({@code InventoryVehicleEntity}) and uses IA's {@code Registration}/{@code NetworkHandler}
 * from a separately packaged addon JAR that depends on IA. Aircraft content is out of scope for 0.1–0.4.
 * See docs/COMPAT_AIRCRAFT.md for the verified extension points and open questions.
 */
public final class AircraftCompat {
    private AircraftCompat() {}

    public static final String MODID = "immersive_aircraft";

    public static IntegrationStatus status() { return IntegrationStatus.detect(MODID, "hna.compat.role.aircraft"); }
}
