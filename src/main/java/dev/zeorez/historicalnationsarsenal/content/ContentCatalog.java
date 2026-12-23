package dev.zeorez.historicalnationsarsenal.content;

import dev.zeorez.historicalnationsarsenal.country.Commonwealth;
import dev.zeorez.historicalnationsarsenal.country.CountryProfile;

import java.util.*;

/**
 * The validated set of country profiles and content definitions read from one {@link ContentSource}.
 * Pure data; used both at runtime and by the offline validator.
 */
public final class ContentCatalog {
    private final Map<String, CountryProfile> countries;
    private final Map<String, ContentDefinition> definitions;
    private final StableIdLedger ledger;
    private final ValidationReport report;

    private ContentCatalog(Map<String, CountryProfile> countries, Map<String, ContentDefinition> definitions,
                           StableIdLedger ledger, ValidationReport report) {
        this.countries = Collections.unmodifiableMap(countries);
        this.definitions = Collections.unmodifiableMap(definitions);
        this.ledger = ledger;
        this.report = report;
    }

    public static ContentCatalog load(ContentSource source) {
        ValidationReport r = new ValidationReport();
        Map<String, CountryProfile> countries = new LinkedHashMap<>();
        for (var f : source.readAll("countries", r)) {
            ContentParser.parseCountry(f.json(), f.relativePath(), r).ifPresent(c -> {
                if (countries.putIfAbsent(c.id(), c) != null) r.error(f.relativePath(), "duplicate country '" + c.id() + "'");
            });
        }
        Map<String, ContentDefinition> defs = new LinkedHashMap<>();
        for (var f : source.readAll("content", r)) {
            for (ContentDefinition d : ContentParser.parseContentFile(f.json(), f.relativePath(), countries, r)) {
                ContentDefinition prev = defs.putIfAbsent(d.id(), d);
                if (prev != null) r.error(f.relativePath(), "duplicate id '" + d.id() + "' (first defined in " + prev.sourceFile() + ")");
            }
        }
        StableIdLedger ledger = source.readOne("id_ledger.json", r).map(j -> StableIdLedger.parse(j, r)).orElseGet(() -> {
            r.error("id_ledger.json", "missing stable-ID ledger");
            return StableIdLedger.empty();
        });
        ledger.check(defs.values(), r);
        for (ContentDefinition d : defs.values()) {
            if (!BehaviorIds.FIREARM.equals(d.behavior())) continue;
            String ammo = d.gameplay().getString("ammo", "");
            if (ammo.isEmpty()) continue;
            ContentDefinition a = defs.get(ammo);
            if (a == null || !"ammunition".equals(a.gameplay().getString("function", "")))
                r.error(d.sourceFile(), d.id() + ": gameplay.ammo '" + ammo + "' is not an ammunition definition");
        }
        for (ContentDefinition d : defs.values())
            if (BehaviorIds.LOADOUT.equals(d.behavior())) checkLoadout(d, defs, r);
        return new ContentCatalog(countries, defs, ledger, r);
    }

    /**
     * A loadout may only combine existing items of its own country or explicitly shared patterns that fit the slot they are put in, and it may not
     * claim an earlier date or a period that any of its items does not have.
     */
    static void checkLoadout(ContentDefinition d, Map<String, ContentDefinition> defs, ValidationReport r) {
        String where = d.sourceFile();
        java.util.List<String[]> parts = new java.util.ArrayList<>();
        for (String slot : GameplayRules.LOADOUT_SLOTS) {
            String id = d.gameplay().getString(slot, "");
            if (!id.isEmpty()) parts.add(new String[]{slot, id});
        }
        var sup = d.gameplay().asMap().get("supplies");
        if (sup != null && sup.isJsonArray())
            for (var e : sup.getAsJsonArray())
                if (e.isJsonObject() && e.getAsJsonObject().has("id")) parts.add(new String[]{"supplies", e.getAsJsonObject().get("id").getAsString()});
        for (String[] p : parts) {
            ContentDefinition item = defs.get(p[1]);
            String at = d.id() + " " + p[0] + " '" + p[1] + "'";
            if (item == null || !item.category().itemBacked()) { r.error(where, at + ": no such item"); continue; }
            if (!Commonwealth.canIssue(item, d.country())) r.error(where, at + ": belongs to country '" + item.country() + "'");
            if (item.retired()) r.error(where, at + ": item is retired");
            switch (p[0]) {
                case "head", "chest", "legs", "feet" -> {
                    if (!BehaviorIds.CLOTHING.equals(item.behavior()) || !p[0].equals(item.gameplay().getString("slot", "")))
                        r.error(where, at + ": is not clothing for the " + p[0] + " slot");
                }
                case "mainhand", "offhand" -> {
                    if (!BehaviorIds.FIREARM.equals(item.behavior()) && !BehaviorIds.EQUIPMENT.equals(item.behavior()))
                        r.error(where, at + ": is not a weapon or equipment");
                }
                default -> {}
            }
            if (item.availability().introduced().isAfter(d.availability().introduced()))
                r.error(where, at + ": introduced " + item.availability().introduced() + ", after the loadout's " + d.availability().introduced());
            for (String period : d.availability().periods())
                if (!item.availability().periods().contains(period))
                    r.error(where, at + ": not available in period '" + period + "'");
        }
    }

    public Map<String, CountryProfile> countries() { return countries; }
    public Map<String, ContentDefinition> definitions() { return definitions; }
    public StableIdLedger ledger() { return ledger; }
    public ValidationReport report() { return report; }

    public Optional<ContentDefinition> get(String id) { return Optional.ofNullable(definitions.get(id)); }
    public Optional<CountryProfile> country(String id) { return Optional.ofNullable(countries.get(id)); }

    /** Definitions sorted for display: country, category order, introduction date, id. */
    public List<ContentDefinition> sorted() {
        List<ContentDefinition> l = new ArrayList<>(definitions.values());
        l.sort(Comparator.comparing(ContentDefinition::country)
                .thenComparing(d -> d.category().ordinal())
                .thenComparing(d -> d.availability().introduced())
                .thenComparing(ContentDefinition::id));
        return l;
    }
}
