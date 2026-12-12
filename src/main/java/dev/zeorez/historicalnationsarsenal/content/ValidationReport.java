package dev.zeorez.historicalnationsarsenal.content;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Collected validation errors (block loading of the offending entry) and warnings. */
public final class ValidationReport {
    private final List<String> errors = new ArrayList<>();
    private final List<String> warnings = new ArrayList<>();

    public void error(String where, String message) { errors.add(where + ": " + message); }
    public void warn(String where, String message) { warnings.add(where + ": " + message); }
    public List<String> errors() { return Collections.unmodifiableList(errors); }
    public List<String> warnings() { return Collections.unmodifiableList(warnings); }
    public boolean ok() { return errors.isEmpty(); }
    public int errorCount() { return errors.size(); }
}
