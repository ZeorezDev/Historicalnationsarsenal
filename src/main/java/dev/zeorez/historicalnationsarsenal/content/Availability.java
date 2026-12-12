package dev.zeorez.historicalnationsarsenal.content;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;

/**
 * Documented historical availability. Dates are given with their documented precision ("1943",
 * "1943-04" or "1943-04-12"); a year-only date is interpreted as 1 January for comparisons, which is
 * the conservative choice: nothing is treated as available before its documented year.
 *
 * @param introduced first documented introduction or adoption
 * @param retired    end of service/production when it matters for the 1936–1950 window, or null
 * @param precision  "year", "month" or "day", as documented
 * @param periods    country-profile period IDs during which the item is representative
 */
public record Availability(LocalDate introduced, LocalDate retired, String precision, List<String> periods, String note) {
    public Availability {
        periods = List.copyOf(periods);
        note = note == null ? "" : note;
    }

    public int introducedYear() { return introduced.getYear(); }

    public boolean availableOn(LocalDate date) {
        return !date.isBefore(introduced) && (retired == null || !date.isAfter(retired));
    }

    /** Parses a documented date of year, month or day precision. */
    public static ParsedDate parseDate(String text) {
        if (text == null || text.isBlank()) throw new IllegalArgumentException("missing date");
        String t = text.trim();
        try {
            if (t.matches("\\d{4}")) return new ParsedDate(LocalDate.of(Integer.parseInt(t), 1, 1), "year");
            if (t.matches("\\d{4}-\\d{2}")) return new ParsedDate(LocalDate.parse(t + "-01"), "month");
            return new ParsedDate(LocalDate.parse(t), "day");
        } catch (DateTimeParseException | NumberFormatException e) {
            throw new IllegalArgumentException("invalid date '" + text + "' (use YYYY, YYYY-MM or YYYY-MM-DD)");
        }
    }

    public record ParsedDate(LocalDate date, String precision) {}

    public String introducedText() {
        return switch (precision) {
            case "year" -> Integer.toString(introduced.getYear());
            case "month" -> introduced.toString().substring(0, 7);
            default -> introduced.toString();
        };
    }
}
