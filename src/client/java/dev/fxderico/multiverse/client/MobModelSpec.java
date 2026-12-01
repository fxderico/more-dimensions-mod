package dev.fxderico.multiverse.client;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Geometry and animation of one mob, read from assets/multiverse/entity_models/NAME.json. */
public final class MobModelSpec {
    public record Anim(String type, float amp, float speed, float phase, float sign, float base, String axis) {
    }

    public record Part(String name, String parent, float[] pivot, float[] box, int[] uv, float[] rot, boolean mirror, List<Anim> anims) {
    }

    public final int textureWidth;
    public final int textureHeight;
    public final List<Part> parts = new ArrayList<>();

    private MobModelSpec(int w, int h) {
        this.textureWidth = w;
        this.textureHeight = h;
    }

    public static MobModelSpec load(String id) {
        String path = "/assets/multiverse/entity_models/" + id + ".json";
        try (InputStream in = MobModelSpec.class.getResourceAsStream(path)) {
            if (in == null) {
                throw new IllegalStateException("Missing mob model " + path);
            }
            JsonObject root = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), JsonObject.class);
            JsonArray tex = root.getAsJsonArray("texture");
            MobModelSpec spec = new MobModelSpec(tex.get(0).getAsInt(), tex.get(1).getAsInt());
            for (JsonElement e : root.getAsJsonArray("parts")) {
                JsonObject o = e.getAsJsonObject();
                List<Anim> anims = new ArrayList<>();
                for (JsonElement a : o.getAsJsonArray("anim")) {
                    JsonObject ao = a.getAsJsonObject();
                    anims.add(new Anim(ao.get("type").getAsString(), f(ao, "amp", 1), f(ao, "speed", 0.1F), f(ao, "phase", 0),
                            f(ao, "sign", 1), f(ao, "base", 0), ao.has("axis") ? ao.get("axis").getAsString() : "x"));
                }
                spec.parts.add(new Part(o.get("name").getAsString(), o.get("parent").isJsonNull() ? null : o.get("parent").getAsString(),
                        floats(o.getAsJsonArray("pivot")), floats(o.getAsJsonArray("box")), ints(o.getAsJsonArray("uv")),
                        floats(o.getAsJsonArray("rot")), o.get("mirror").getAsBoolean(), anims));
            }
            return spec;
        } catch (IOException ex) {
            throw new IllegalStateException("Could not read mob model " + id, ex);
        }
    }

    private static float f(JsonObject o, String key, float fallback) {
        return o.has(key) ? o.get(key).getAsFloat() : fallback;
    }

    private static float[] floats(JsonArray a) {
        float[] out = new float[a.size()];
        for (int i = 0; i < out.length; i++) {
            out[i] = a.get(i).getAsFloat();
        }
        return out;
    }

    private static int[] ints(JsonArray a) {
        int[] out = new int[a.size()];
        for (int i = 0; i < out.length; i++) {
            out[i] = a.get(i).getAsInt();
        }
        return out;
    }
}
