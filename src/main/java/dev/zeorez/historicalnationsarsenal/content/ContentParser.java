package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.zeorez.historicalnationsarsenal.country.CountryProfile;

import java.time.LocalDate;
import java.util.*;
import java.util.regex.Pattern;

/** Parses and validates country profiles and content definitions. Free of Minecraft classes. */
public final class ContentParser {
    private ContentParser() {}

    public static final Pattern ID = Pattern.compile("[a-z0-9][a-z0-9_]{1,63}");
    /** The mod covers 1936–1950; earlier introductions are allowed (equipment in service in 1936). */
    public static final LocalDate EARLIEST = LocalDate.of(1870, 1, 1);
    public static final LocalDate LATEST = LocalDate.of(1950, 12, 31);
    public static final Set<String> KNOWN_INTEGRATIONS = Set.of("recruits", "workers", "immersive_aircraft", "mts", "hnc_calendar");

    // ---------------------------------------------------------------- country profiles

    public static Optional<CountryProfile> parseCountry(JsonElement el, String file, ValidationReport r) {
        if (el == null || !el.isJsonObject()) { r.error(file, "country profile must be a JSON object"); return Optional.empty(); }
        JsonObject o = el.getAsJsonObject();
        String id = str(o, "id");
        if (id == null || !ID.matcher(id).matches()) { r.error(file, "invalid or missing country 'id'"); return Optional.empty(); }
        String code = Objects.requireNonNullElse(str(o, "code"), "");
        List<CountryProfile.Period> periods = new ArrayList<>();
        JsonArray arr = o.has("periods") && o.get("periods").isJsonArray() ? o.getAsJsonArray("periods") : new JsonArray();
        if (arr.isEmpty()) r.error(file, "country '" + id + "' declares no historical periods");
        LocalDate previousEnd = null;
        Set<String> seen = new HashSet<>();
        for (JsonElement pe : arr) {
            if (!pe.isJsonObject()) { r.error(file, "period entries must be objects"); continue; }
            JsonObject p = pe.getAsJsonObject();
            String pid = str(p, "id");
            try {
                LocalDate from = LocalDate.parse(str(p, "from"));
                LocalDate to = LocalDate.parse(str(p, "to"));
                if (pid == null || !ID.matcher(pid).matches()) { r.error(file, "invalid period id"); continue; }
                if (!seen.add(pid)) { r.error(file, "duplicate period '" + pid + "'"); continue; }
                if (to.isBefore(from)) { r.error(file, "period '" + pid + "' ends before it starts"); continue; }
                if (previousEnd != null && !from.equals(previousEnd.plusDays(1)))
                    r.warn(file, "period '" + pid + "' is not contiguous with the previous period");
                previousEnd = to;
                periods.add(new CountryProfile.Period(pid, from, to));
            } catch (RuntimeException e) {
                r.error(file, "period '" + pid + "' needs ISO 'from' and 'to' dates");
            }
        }
        return Optional.of(new CountryProfile(id, code, periods, file));
    }

    // ---------------------------------------------------------------- content definitions

    /** A content file holds either one definition object or {@code {"items":[...]}}. */
    public static List<ContentDefinition> parseContentFile(JsonElement el, String file,
                                                          Map<String, CountryProfile> countries, ValidationReport r) {
        List<ContentDefinition> out = new ArrayList<>();
        if (el != null && el.isJsonObject() && el.getAsJsonObject().has("items")) {
            JsonElement items = el.getAsJsonObject().get("items");
            if (!items.isJsonArray()) { r.error(file, "'items' must be an array"); return out; }
            for (JsonElement e : items.getAsJsonArray()) parseDefinition(e, file, countries, r).ifPresent(out::add);
        } else {
            parseDefinition(el, file, countries, r).ifPresent(out::add);
        }
        return out;
    }

    public static Optional<ContentDefinition> parseDefinition(JsonElement el, String file,
                                                             Map<String, CountryProfile> countries, ValidationReport r) {
        if (el == null || !el.isJsonObject()) { r.error(file, "definition must be a JSON object"); return Optional.empty(); }
        JsonObject o = el.getAsJsonObject();
        String id = str(o, "id");
        if (id == null || !ID.matcher(id).matches()) {
            r.error(file, "invalid or missing 'id' (lower-case letters, digits, underscore; 2–64 chars)");
            return Optional.empty();
        }
        String where = file + "#" + id;
        int before = r.errorCount();

        String country = str(o, "country");
        CountryProfile profile = country == null ? null : countries.get(country);
        if (profile == null) r.error(where, "unknown country profile '" + country + "'");

        ContentCategory category = ContentCategory.byId(str(o, "category")).orElse(null);
        if (category == null) r.error(where, "unknown category '" + str(o, "category") + "'");

        String behavior = str(o, "behavior");
        if (behavior == null || !BehaviorIds.known(behavior)) r.error(where, "unknown behavior '" + behavior + "'");
        else if (category != null && !BehaviorIds.allows(behavior, category))
            r.error(where, "behavior '" + behavior + "' cannot serve category '" + category.id() + "'");

        String historicalName = str(o, "historical_name");
        if (historicalName == null || historicalName.isBlank()) r.error(where, "missing 'historical_name'");

        Availability availability = parseAvailability(o, where, profile, r);
        ModelReference model = parseModel(o, where, category, r);

        Set<String> integrations = new LinkedHashSet<>();
        if (o.has("integrations") && o.get("integrations").isJsonArray()) {
            for (JsonElement e : o.getAsJsonArray("integrations")) {
                String s = e.getAsString();
                if (!KNOWN_INTEGRATIONS.contains(s)) r.warn(where, "unknown integration '" + s + "'");
                integrations.add(s);
            }
        }

        List<HistoricalReference> refs = new ArrayList<>();
        if (o.has("references") && o.get("references").isJsonArray()) {
            for (JsonElement e : o.getAsJsonArray("references")) {
                if (!e.isJsonObject()) continue;
                JsonObject ro = e.getAsJsonObject();
                HistoricalReference ref = new HistoricalReference(str(ro, "title"), str(ro, "institution"), str(ro, "url"), str(ro, "note"));
                if (ref.title().isEmpty()) r.error(where, "reference without 'title'");
                else refs.add(ref);
            }
        }
        if (refs.isEmpty()) r.error(where, "at least one historical reference is required");

        ContentDefinition.Status status = ContentDefinition.Status.ACTIVE;
        String st = str(o, "status");
        if (st != null) {
            try { status = ContentDefinition.Status.valueOf(st.toUpperCase(Locale.ROOT)); }
            catch (IllegalArgumentException e) { r.error(where, "status must be 'active' or 'retired'"); }
        }

        JsonObject gameplay = o.has("gameplay") && o.get("gameplay").isJsonObject() ? o.getAsJsonObject("gameplay") : new JsonObject();
        if (behavior != null) GameplayRules.check(behavior, gameplay, where, r);
        if (r.errorCount() != before) return Optional.empty();
        return Optional.of(new ContentDefinition(id, country, category, behavior, historicalName, availability, model,
                GameplayValues.of(gameplay), integrations, refs, status, file));
    }

    private static Availability parseAvailability(JsonObject o, String where, CountryProfile profile, ValidationReport r) {
        JsonObject a = o.has("availability") && o.get("availability").isJsonObject() ? o.getAsJsonObject("availability") : null;
        if (a == null) { r.error(where, "missing 'availability' (documented introduction date is mandatory)"); return null; }
        Availability.ParsedDate intro;
        LocalDate retired = null;
        try {
            intro = Availability.parseDate(str(a, "introduced"));
        } catch (IllegalArgumentException e) {
            r.error(where, "availability.introduced: " + e.getMessage());
            return null;
        }
        if (intro.date().isBefore(EARLIEST) || intro.date().isAfter(LATEST))
            r.error(where, "introduction " + intro.date().getYear() + " is outside the supported range");
        if (a.has("retired") && !a.get("retired").isJsonNull()) {
            try {
                Availability.ParsedDate rd = Availability.parseDate(str(a, "retired"));
                // a year-precision retirement means "until the end of that year"
                retired = switch (rd.precision()) {
                    case "year" -> rd.date().withMonth(12).withDayOfMonth(31);
                    case "month" -> rd.date().withDayOfMonth(rd.date().lengthOfMonth());
                    default -> rd.date();
                };
                if (retired.isBefore(intro.date())) r.error(where, "availability.retired is before introduced");
            } catch (IllegalArgumentException e) {
                r.error(where, "availability.retired: " + e.getMessage());
            }
        }
        List<String> periods = new ArrayList<>();
        if (a.has("periods") && a.get("periods").isJsonArray())
            for (JsonElement e : a.getAsJsonArray("periods")) periods.add(e.getAsString());
        if (periods.isEmpty()) r.error(where, "availability.periods must list at least one country period");
        if (profile != null) {
            for (String pid : periods) {
                Optional<CountryProfile.Period> p = profile.period(pid);
                if (p.isEmpty()) { r.error(where, "unknown period '" + pid + "' for country '" + profile.id() + "'"); continue; }
                // Late-war or postwar items must never be labelled as available in an earlier period.
                if (p.get().to().isBefore(intro.date()))
                    r.error(where, "period '" + pid + "' ends (" + p.get().to() + ") before the documented introduction " + intro.date());
                if (retired != null && p.get().from().isAfter(retired))
                    r.error(where, "period '" + pid + "' starts after the documented retirement " + retired);
            }
        }
        return new Availability(intro.date(), retired, intro.precision(), periods, str(a, "note"));
    }

    private static ModelReference parseModel(JsonObject o, String where, ContentCategory category, ValidationReport r) {
        JsonObject m = o.has("model") && o.get("model").isJsonObject() ? o.getAsJsonObject("model") : new JsonObject();
        ModelReference ref = new ModelReference(str(m, "model"), str(m, "texture"), str(m, "animation"), str(m, "blockbench"));
        if (category != null && category.itemBacked()) {
            if (ref.model().isEmpty()) r.error(where, "model.model is required for item-backed content");
            if (ref.texture().isEmpty()) r.error(where, "model.texture is required for item-backed content");
            if (ref.blockbenchSource().isEmpty()) r.error(where, "model.blockbench (editable .bbmodel source) is required");
        }
        return ref;
    }

    static String str(JsonObject o, String key) {
        if (o == null || !o.has(key) || o.get(key).isJsonNull()) return null;
        JsonElement e = o.get(key);
        return e.isJsonPrimitive() ? e.getAsString() : null;
    }
}
