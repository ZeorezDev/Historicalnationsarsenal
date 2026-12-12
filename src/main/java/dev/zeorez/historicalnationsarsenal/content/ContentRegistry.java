package dev.zeorez.historicalnationsarsenal.content;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import net.minecraftforge.event.server.ServerAboutToStartEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Stream;

/**
 * Runtime holder of the bundled content catalog plus server-side gameplay overrides.
 *
 * Content IDs come only from the mod JAR, because Forge synchronizes item registries with clients:
 * a server-only ID would make every client fail to connect. External files may therefore only
 * override gameplay values of existing IDs.
 */
public final class ContentRegistry {
    private ContentRegistry() {}

    private static volatile ContentCatalog catalog;
    private static final Map<String, GameplayValues> OVERRIDES = new ConcurrentHashMap<>();

    public static void loadBundled() {
        Path root = ModList.get().getModFileById(HistoricalNationsArsenal.MODID).getFile().findResource("hna");
        catalog = ContentCatalog.load(new ContentSource(root));
        ValidationReport r = catalog.report();
        r.warnings().forEach(w -> HistoricalNationsArsenal.LOGGER.warn("[HNA content] {}", w));
        r.errors().forEach(e -> HistoricalNationsArsenal.LOGGER.error("[HNA content] {}", e));
        HistoricalNationsArsenal.LOGGER.info("[HNA content] {} country profile(s), {} definition(s), {} error(s)",
                catalog.countries().size(), catalog.definitions().size(), r.errors().size());
    }

    public static ContentCatalog catalog() {
        if (catalog == null) throw new IllegalStateException("content catalog not loaded");
        return catalog;
    }

    /** Effective gameplay values: bundled values overlaid by the server's override file, if any. */
    public static GameplayValues gameplay(ContentDefinition d) {
        return OVERRIDES.getOrDefault(d.id(), d.gameplay());
    }

    public static void onServerAboutToStart(ServerAboutToStartEvent event) {
        OVERRIDES.clear();
        if (!HnaConfig.LOAD_OVERRIDES.get()) return;
        Path dir = FMLPaths.CONFIGDIR.get().resolve(HistoricalNationsArsenal.MODID).resolve("overrides");
        if (!Files.isDirectory(dir)) return;
        List<Path> files;
        try (Stream<Path> s = Files.list(dir)) {
            files = s.filter(p -> p.toString().endsWith(".json")).sorted().toList();
        } catch (Exception e) {
            HistoricalNationsArsenal.LOGGER.error("[HNA content] cannot list overrides: {}", e.getMessage());
            return;
        }
        for (Path p : files) {
            try (Reader rd = Files.newBufferedReader(p, StandardCharsets.UTF_8)) {
                JsonObject root = JsonParser.parseReader(rd).getAsJsonObject();
                JsonObject ov = root.getAsJsonObject("overrides");
                for (Map.Entry<String, JsonElement> e : ov.entrySet()) {
                    ContentDefinition d = catalog.definitions().get(e.getKey());
                    if (d == null) {
                        HistoricalNationsArsenal.LOGGER.warn("[HNA content] {}: override for unknown id '{}' ignored (overrides cannot add content)",
                                p.getFileName(), e.getKey());
                        continue;
                    }
                    OVERRIDES.put(d.id(), gameplay(d).overlay(e.getValue().getAsJsonObject()));
                }
            } catch (Exception e) {
                HistoricalNationsArsenal.LOGGER.error("[HNA content] invalid override file {}: {}", p.getFileName(), e.getMessage());
            }
        }
        HistoricalNationsArsenal.LOGGER.info("[HNA content] {} gameplay override(s) active", OVERRIDES.size());
    }
}
