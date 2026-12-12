package dev.zeorez.historicalnationsarsenal.country;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

/**
 * A historical equipment profile: the country whose historical equipment a nation fields. It is
 * independent from the HNC nation's name, government, ideology, borders and flag.
 */
public record CountryProfile(String id, String isoLikeCode, List<Period> periods, String sourceFile) {
    public CountryProfile {
        periods = List.copyOf(periods);
    }

    /**
     * A documented historical period of the country, used to classify content. Periods are
     * contiguous and ordered; they never imply that a state continued past its documented end.
     */
    public record Period(String id, LocalDate from, LocalDate to) {
        public boolean contains(LocalDate d) { return !d.isBefore(from) && !d.isAfter(to); }
        public String translationKey(String country) { return "hna.period." + country + "." + id; }
    }

    public String translationKey() { return "hna.country." + id; }
    public String descriptionKey() { return "hna.country." + id + ".desc"; }

    public Optional<Period> period(String periodId) {
        return periods.stream().filter(p -> p.id().equals(periodId)).findFirst();
    }

    public Optional<Period> periodOn(LocalDate date) {
        return periods.stream().filter(p -> p.contains(date)).findFirst();
    }
}
