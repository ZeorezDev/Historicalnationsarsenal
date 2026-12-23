package dev.zeorez.historicalnationsarsenal.country;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import java.util.Set;

/** Issue from physical stocks is distinct from the right to manufacture a design. */
public final class Commonwealth {
    private Commonwealth() {}
    public static final String UK = "united_kingdom";
    public static final Set<String> PROFILES = Set.of(UK, "canada", "australia", "new_zealand",
            "india", "south_africa", "british_west_africa");

    public static boolean shared(ContentDefinition d, String profile) {
        return UK.equals(d.country()) && PROFILES.contains(profile) && d.gameplay().getBoolean("shared_issue", false);
    }

    public static boolean canIssue(ContentDefinition d, String profile) {
        return d.country().equals(profile) || shared(d, profile);
    }

    public static boolean strict(String profile) {
        return "soviet_union".equals(profile) || PROFILES.contains(profile);
    }
}
