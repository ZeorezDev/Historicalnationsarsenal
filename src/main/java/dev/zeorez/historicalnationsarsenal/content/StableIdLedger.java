package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonElement;

import java.util.*;

/**
 * Every content ID that has ever shipped. Removing a shipped ID would delete items from existing
 * worlds and break registry sync, so a shipped ID must keep a definition (as RETIRED if obsolete).
 */
public final class StableIdLedger {
    private final Set<String> ids;

    private StableIdLedger(Set<String> ids) { this.ids = Collections.unmodifiableSet(ids); }

    public static StableIdLedger parse(JsonElement el, ValidationReport r) {
        Set<String> ids = new LinkedHashSet<>();
        if (el != null && el.isJsonObject() && el.getAsJsonObject().has("ids")) {
            for (JsonElement e : el.getAsJsonObject().getAsJsonArray("ids")) {
                String id = e.getAsString();
                if (!ids.add(id)) r.warn("id_ledger.json", "duplicate id '" + id + "'");
            }
        } else if (el != null) {
            r.error("id_ledger.json", "expected {\"ids\": [...]}");
        }
        return new StableIdLedger(ids);
    }

    public static StableIdLedger empty() { return new StableIdLedger(Set.of()); }

    public Set<String> ids() { return ids; }

    /** Cross-checks the ledger with the loaded definitions. */
    public void check(Collection<ContentDefinition> definitions, ValidationReport r) {
        Set<String> defined = new HashSet<>();
        for (ContentDefinition d : definitions) {
            if (!d.category().itemBacked()) continue;
            defined.add(d.id());
            if (!ids.contains(d.id())) r.error("id_ledger.json", "registered id '" + d.id() + "' is missing from the stable-ID ledger");
        }
        for (String id : ids)
            if (!defined.contains(id)) r.error("id_ledger.json", "shipped id '" + id + "' has no definition; keep it and mark it \"status\": \"retired\"");
    }
}
