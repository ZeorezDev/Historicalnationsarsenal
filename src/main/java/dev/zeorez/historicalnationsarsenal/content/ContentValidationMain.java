package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.zeorez.historicalnationsarsenal.country.CountryProfile;

import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Offline validator run by {@code gradlew validateContent} (and {@code check}). Validates bundled
 * profiles and definitions, the stable-ID ledger, asset and .bbmodel presence, English/Turkish
 * localization parity, and runs parser self-tests. Exits non-zero on any error.
 */
public final class ContentValidationMain {
    private static final String NS = "historical_nations_arsenal";

    public static void main(String[] args) throws Exception {
        Path project = Path.of(args.length > 0 ? args[0] : ".").toAbsolutePath().normalize();
        Path resources = project.resolve("src/main/resources");
        ContentCatalog catalog = ContentCatalog.load(new ContentSource(resources.resolve("hna")));
        ValidationReport r = new ValidationReport();
        catalog.report().errors().forEach(e -> r.error("catalog", e));
        catalog.report().warnings().forEach(w -> r.warn("catalog", w));

        Map<String, String> en = lang(resources, "en_us", r);
        Map<String, String> tr = lang(resources, "tr_tr", r);
        for (String k : en.keySet()) if (!tr.containsKey(k)) r.error("tr_tr.json", "missing key " + k);
        for (String k : tr.keySet()) if (!en.containsKey(k)) r.error("en_us.json", "missing key " + k);

        Set<String> required = new LinkedHashSet<>();
        for (ContentCategory c : ContentCategory.values()) required.add(c.translationKey());
        for (CountryProfile c : catalog.countries().values()) {
            required.add(c.translationKey());
            required.add(c.descriptionKey());
            for (CountryProfile.Period p : c.periods()) required.add(p.translationKey(c.id()));
        }
        Path assets = resources.resolve("assets/" + NS);
        for (ContentDefinition d : catalog.definitions().values()) {
            if (BehaviorIds.LOADOUT.equals(d.behavior())) {
                required.add("hna.loadout." + d.id());
                required.add("hna.loadout." + d.id() + ".desc");
                required.add("hna.loadout.role." + d.gameplay().getString("role", ""));
            }
            if (!d.category().itemBacked()) continue;
            required.add(d.translationKey());
            required.add(d.descriptionKey());
            String where = d.sourceFile() + "#" + d.id();
            if (!Files.exists(assets.resolve(d.model().model()))) r.error(where, "model not found: " + d.model().model());
            if (!Files.exists(assets.resolve(d.model().texture()))) r.error(where, "texture not found: " + d.model().texture());
            if (!Files.exists(project.resolve(d.model().blockbenchSource()))) r.error(where, "Blockbench source not found: " + d.model().blockbenchSource());
            if (d.references().stream().anyMatch(ref -> ref.title().startsWith("PENDING")))
                r.warn(where, "historical reference still pending verification");
            if (!Files.exists(assets.resolve("models/item/" + d.id() + ".json"))) r.error(where, "item model not found: models/item/" + d.id() + ".json");
            if (d.model().hasAnimation() && !Files.exists(assets.resolve(d.model().animation())))
                r.error(where, "animation not found: " + d.model().animation());
        }
        for (String k : required) {
            if (!en.containsKey(k)) r.error("en_us.json", "missing key " + k);
            if (!tr.containsKey(k)) r.error("tr_tr.json", "missing key " + k);
        }

        selfTest(r);
        if (r.ok()) dev.zeorez.historicalnationsarsenal.industry.ProductionPlan.validate(catalog);
        if (r.ok()) dev.zeorez.historicalnationsarsenal.technology.TechnologyChecks.run(catalog);

        System.out.println("Historical Nations Arsenal content validation");
        System.out.println("  countries:   " + catalog.countries().keySet());
        System.out.println("  definitions: " + catalog.definitions().size()
                + " (item-backed: " + catalog.definitions().values().stream().filter(d -> d.category().itemBacked()).count() + ")");
        System.out.println("  ledger ids:  " + catalog.ledger().ids().size());
        System.out.println("  lang keys:   en_us=" + en.size() + " tr_tr=" + tr.size());
        r.warnings().forEach(w -> System.out.println("  WARN  " + w));
        r.errors().forEach(e -> System.out.println("  ERROR " + e));
        if (!r.ok()) {
            System.out.println("FAILED with " + r.errors().size() + " error(s)");
            System.exit(1);
        }
        System.out.println("OK");
    }

    private static Map<String, String> lang(Path resources, String code, ValidationReport r) {
        Path p = resources.resolve("assets/" + NS + "/lang/" + code + ".json");
        Map<String, String> m = new LinkedHashMap<>();
        try (Reader rd = Files.newBufferedReader(p, StandardCharsets.UTF_8)) {
            JsonObject o = JsonParser.parseReader(rd).getAsJsonObject();
            o.entrySet().forEach(e -> m.put(e.getKey(), e.getValue().getAsString()));
        } catch (Exception e) {
            r.error(code + ".json", "cannot read: " + e.getMessage());
        }
        return m;
    }

    /** Parser regression checks: each fixture must be rejected for the stated reason. */
    private static void selfTest(ValidationReport out) {
        ValidationReport cr = new ValidationReport();
        CountryProfile de = ContentParser.parseCountry(JsonParser.parseString("""
                {"id":"testland","periods":[
                  {"id":"prewar","from":"1936-01-01","to":"1939-08-31"},
                  {"id":"wartime","from":"1939-09-01","to":"1945-05-08"}]}"""), "selftest", cr).orElseThrow();
        Map<String, CountryProfile> countries = Map.of(de.id(), de);
        String base = """
                {"id":"t_item","country":"testland","category":"helmet","behavior":"clothing","historical_name":"T",
                 "availability":{"introduced":"%s","periods":["%s"]},
                 "model":{"model":"m","texture":"t","blockbench":"b"},
                 "references":[{"title":"Ref"}]%s}""";
        expect(out, countries, base.formatted("1935", "prewar", ""), true, "valid fixture");
        expect(out, countries, base.formatted("1943", "prewar", ""), false, "1943 item labelled prewar");
        expect(out, countries, base.formatted("1943", "nonexistent", ""), false, "unknown period");
        expect(out, countries, base.formatted("19x3", "wartime", ""), false, "bad date");
        expect(out, countries, base.formatted("1940", "wartime", "").replace("\"clothing\"", "\"firearm\""), false, "behavior/category mismatch");
        expect(out, countries, base.formatted("1940", "wartime", "").replace("[{\"title\":\"Ref\"}]", "[]"), false, "no references");
        expect(out, countries, base.formatted("1940", "wartime", "").replace("\"blockbench\":\"b\"", "\"blockbench\":\"\""), false, "no .bbmodel source");
        expect(out, countries, base.formatted("1940", "wartime", ",\"status\":\"retired\""), true, "retired fixture");

        // Loadout cross-checks against the catalog.
        Map<String, ContentDefinition> defs = new LinkedHashMap<>();
        ContentParser.parseDefinition(JsonParser.parseString(base.formatted("1940", "wartime", "")
                .replace("\"behavior\":\"clothing\"", "\"behavior\":\"clothing\",\"gameplay\":{\"slot\":\"head\"}")), "selftest", countries, cr)
                .ifPresent(d -> defs.put(d.id(), d));
        String lo = """
                {"id":"t_lo","country":"testland","category":"military_loadout","behavior":"loadout","historical_name":"L",
                 "availability":{"introduced":"%s","periods":["wartime"]},"references":[{"title":"Ref"}],
                 "gameplay":{"role":"rifleman",%s}}""";
        expectLoadout(out, countries, defs, lo.formatted("1941", "\"head\":\"t_item\""), true, "valid loadout");
        expectLoadout(out, countries, defs, lo.formatted("1941", "\"chest\":\"t_item\""), false, "helmet in chest slot");
        expectLoadout(out, countries, defs, lo.formatted("1939-10", "\"head\":\"t_item\""), false, "loadout dated before its item");
        expectLoadout(out, countries, defs, lo.formatted("1941", "\"head\":\"t_missing\""), false, "unknown item");
        expectLoadout(out, countries, defs, lo.formatted("1941", "\"supplies\":[{\"id\":\"t_item\",\"count\":999}]"), false, "supply count out of range");
    }

    private static void expectLoadout(ValidationReport out, Map<String, CountryProfile> countries, Map<String, ContentDefinition> defs,
                                      String json, boolean valid, String label) {
        ValidationReport r = new ValidationReport();
        ContentParser.parseDefinition(JsonParser.parseString(json), "selftest", countries, r)
                .ifPresent(d -> ContentCatalog.checkLoadout(d, defs, r));
        if (r.ok() != valid) out.error("selftest", label + ": expected " + (valid ? "accept" : "reject") + " but got " + r.errors());
    }

    private static void expect(ValidationReport out, Map<String, CountryProfile> countries, String json, boolean valid, String label) {
        ValidationReport r = new ValidationReport();
        boolean parsed = ContentParser.parseDefinition(JsonParser.parseString(json), "selftest", countries, r).isPresent();
        if (parsed != valid) out.error("selftest", label + ": expected " + (valid ? "accept" : "reject") + " but got " + r.errors());
    }
}
