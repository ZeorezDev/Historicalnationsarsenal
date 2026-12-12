package dev.zeorez.historicalnationsarsenal.content;

import java.util.List;
import java.util.Set;

/**
 * One historical content item. Definitions are immutable and keyed by a stable registry ID which,
 * once shipped, is never removed (see {@link StableIdLedger}); obsolete entries become RETIRED.
 *
 * @param id              stable registry path, e.g. {@code de_m35_steel_helmet}
 * @param country         country profile ID of historical origin (not present-day ownership)
 * @param category        equipment category
 * @param behavior        shared gameplay implementation key (see {@link BehaviorIds})
 * @param historicalName  original-language designation shown in tooltips
 * @param availability    documented historical availability
 * @param model           model/texture/animation references
 * @param gameplay        abstract gameplay values
 * @param integrations    supported integrations, e.g. "recruits", "workers"
 * @param references      cited historical sources (at least one)
 * @param status          ACTIVE or RETIRED
 */
public record ContentDefinition(
        String id,
        String country,
        ContentCategory category,
        String behavior,
        String historicalName,
        Availability availability,
        ModelReference model,
        GameplayValues gameplay,
        Set<String> integrations,
        List<HistoricalReference> references,
        Status status,
        String sourceFile) {

    public enum Status { ACTIVE, RETIRED }

    public ContentDefinition {
        integrations = Set.copyOf(integrations);
        references = List.copyOf(references);
    }

    public String translationKey() { return "item.historical_nations_arsenal." + id; }
    public String descriptionKey() { return translationKey() + ".desc"; }
    public boolean retired() { return status == Status.RETIRED; }

    public ContentDefinition withGameplay(GameplayValues values) {
        return new ContentDefinition(id, country, category, behavior, historicalName, availability, model,
                values, integrations, references, status, sourceFile);
    }
}
