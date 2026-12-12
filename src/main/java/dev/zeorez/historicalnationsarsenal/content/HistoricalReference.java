package dev.zeorez.historicalnationsarsenal.content;

/** One cited historical source: museum catalog entry, archive record, period photograph or reference work. */
public record HistoricalReference(String title, String institution, String url, String note) {
    public HistoricalReference {
        title = title == null ? "" : title.trim();
        institution = institution == null ? "" : institution.trim();
        url = url == null ? "" : url.trim();
        note = note == null ? "" : note.trim();
    }
}
