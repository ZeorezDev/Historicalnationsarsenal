package dev.zeorez.historicalnationsarsenal.compat.vehicles;

import dev.zeorez.historicalnationsarsenal.compat.IntegrationStatus;

/**
 * Compatibility boundary for ground vehicles built on Immersive Vehicles (Minecraft Transport
 * Simulator). Vehicles are delivered as a separate MTS content pack (OBJ models with a single PNG
 * texture each, JSON definitions under assets/&lt;packid&gt;/jsondefs), not as Forge entities of this
 * mod. Vehicle content is out of scope for 0.1–0.4. See docs/COMPAT_VEHICLES.md.
 */
public final class VehicleCompat {
    private VehicleCompat() {}

    public static final String MODID = "mts";

    public static IntegrationStatus status() { return IntegrationStatus.detect(MODID, "hna.compat.role.vehicles"); }
}
