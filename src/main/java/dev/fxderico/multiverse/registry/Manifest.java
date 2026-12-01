package dev.fxderico.multiverse.registry;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Reads multiverse_manifest.json, written by tools/generate.py, so registry ids always match the assets. */
public final class Manifest {
    public record BlockEntry(String id, String kind, int light, boolean stairsSlab, String drop) {
    }

    public record RealmEntry(String id, String name, String base, int color, String defaultFrame) {
    }

    private static final List<BlockEntry> BLOCKS = new ArrayList<>();
    private static final List<String> ITEMS = new ArrayList<>();
    private static final List<RealmEntry> REALMS = new ArrayList<>();
    private static final List<String> MOBS = new ArrayList<>();
    private static boolean loaded;

    private Manifest() {
    }

    public static synchronized void load() {
        if (loaded) {
            return;
        }
        try (InputStream in = Manifest.class.getResourceAsStream("/multiverse_manifest.json")) {
            if (in == null) {
                throw new IllegalStateException("multiverse_manifest.json is missing from the mod jar");
            }
            JsonObject root = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), JsonObject.class);
            root.getAsJsonArray("blocks").forEach(e -> {
                JsonObject o = e.getAsJsonObject();
                BLOCKS.add(new BlockEntry(o.get("id").getAsString(), o.get("kind").getAsString(), o.get("light").getAsInt(),
                        o.get("stairs_slab").getAsBoolean(), o.get("drop").isJsonNull() ? null : o.get("drop").getAsString()));
            });
            root.getAsJsonArray("items").forEach(e -> ITEMS.add(e.getAsString()));
            root.getAsJsonArray("mobs").forEach(e -> MOBS.add(e.getAsString()));
            root.getAsJsonArray("realms").forEach(e -> {
                JsonObject o = e.getAsJsonObject();
                REALMS.add(new RealmEntry(o.get("id").getAsString(), o.get("name").getAsString(), o.get("base").getAsString(),
                        o.get("color").getAsInt(), o.get("default_frame").getAsString()));
            });
        } catch (IOException e) {
            throw new IllegalStateException("Could not read the Multiverse manifest", e);
        }
        loaded = true;
    }

    public static List<BlockEntry> blocks() {
        return BLOCKS;
    }

    public static List<String> items() {
        return ITEMS;
    }

    public static List<RealmEntry> realms() {
        return REALMS;
    }

    public static List<String> mobs() {
        return MOBS;
    }
}
