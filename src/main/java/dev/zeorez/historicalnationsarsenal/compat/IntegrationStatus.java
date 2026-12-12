package dev.zeorez.historicalnationsarsenal.compat;

import net.minecraftforge.fml.ModList;

/** Presence and version of an optional third-party integration, for /hna compat and logs. */
public record IntegrationStatus(String modId, String roleKey, boolean loaded, String version) {
    public static IntegrationStatus detect(String modId, String roleKey) {
        var c = ModList.get().getModContainerById(modId);
        return new IntegrationStatus(modId, roleKey, c.isPresent(), c.map(x -> x.getModInfo().getVersion().toString()).orElse("-"));
    }
}
