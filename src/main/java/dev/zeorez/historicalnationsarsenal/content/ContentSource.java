package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonElement;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.stream.Stream;

/**
 * Reads bundled JSON below a root directory: the mod file's {@code hna/} folder at runtime, or
 * {@code src/main/resources/hna} in the offline validator. Directory walking avoids hand-kept indexes.
 */
public final class ContentSource {
    private final Path root;

    public ContentSource(Path root) { this.root = root; }

    public Path root() { return root; }

    public record JsonFile(String relativePath, JsonElement json) {}

    /** All {@code .json} files under {@code root/sub}, sorted by path for deterministic registration order. */
    public List<JsonFile> readAll(String sub, ValidationReport report) {
        List<JsonFile> out = new ArrayList<>();
        Path dir = root.resolve(sub);
        if (!Files.isDirectory(dir)) return out;
        List<Path> files;
        try (Stream<Path> s = Files.walk(dir)) {
            files = s.filter(p -> p.getFileName().toString().endsWith(".json")).sorted().toList();
        } catch (IOException e) {
            report.error(sub, "cannot list directory: " + e.getMessage());
            return out;
        }
        for (Path p : files) {
            String rel = root.relativize(p).toString().replace('\\', '/');
            read(p, rel, report).ifPresent(j -> out.add(new JsonFile(rel, j)));
        }
        return out;
    }

    public Optional<JsonElement> readOne(String relative, ValidationReport report) {
        Path p = root.resolve(relative);
        if (!Files.isRegularFile(p)) return Optional.empty();
        return read(p, relative, report);
    }

    private static Optional<JsonElement> read(Path p, String rel, ValidationReport report) {
        try (Reader r = Files.newBufferedReader(p, StandardCharsets.UTF_8)) {
            return Optional.of(JsonParser.parseReader(r));
        } catch (Exception e) {
            report.error(rel, "invalid JSON: " + e.getMessage());
            return Optional.empty();
        }
    }
}
