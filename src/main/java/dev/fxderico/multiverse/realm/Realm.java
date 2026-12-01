package dev.fxderico.multiverse.realm;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.block.RealmPortalBlock;
import dev.fxderico.multiverse.registry.Manifest;
import dev.fxderico.multiverse.registry.ModPortals;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.tag.TagKey;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.world.World;

/** One custom dimension and the portal that leads to it. */
public final class Realm {
    private static final List<Realm> ALL = new ArrayList<>();

    /** Block used when a portal has to be generated in the destination. */
    private static final Map<String, Block> DEFAULT_FRAME = Map.of(
            "aether", Blocks.GLOWSTONE,
            "honey", Blocks.HONEY_BLOCK,
            "magma", Blocks.MAGMA_BLOCK,
            "mushroom", Blocks.RED_MUSHROOM_BLOCK,
            "warden", Blocks.SCULK,
            "frozen", Blocks.PACKED_ICE,
            "crystal", Blocks.AMETHYST_BLOCK,
            "slime", Blocks.SLIME_BLOCK);

    private final String id;
    private final String displayName;
    private final RegistryKey<World> worldKey;
    private final TagKey<Block> frameTag;
    private final Block defaultFrame;
    private final Identifier baseBlockId;
    private final int particleColor;

    private Realm(String id, String displayName, String base, int color) {
        this.id = id;
        this.displayName = displayName;
        this.worldKey = RegistryKey.of(RegistryKeys.WORLD, Multiverse.id(id));
        this.frameTag = TagKey.of(RegistryKeys.BLOCK, Multiverse.id("frames/" + id));
        this.defaultFrame = DEFAULT_FRAME.get(id);
        this.baseBlockId = Identifier.of(base);
        this.particleColor = color;
    }

    public static synchronized void init() {
        if (!ALL.isEmpty()) {
            return;
        }
        for (Manifest.RealmEntry e : Manifest.realms()) {
            ALL.add(new Realm(e.id(), e.name(), e.base(), e.color()));
        }
    }

    public static List<Realm> all() {
        init();
        return Collections.unmodifiableList(ALL);
    }

    public static Optional<Realm> byId(String id) {
        return all().stream().filter(r -> r.id.equals(id)).findFirst();
    }

    public static Optional<Realm> byWorld(RegistryKey<World> key) {
        return all().stream().filter(r -> r.worldKey.equals(key)).findFirst();
    }

    public static Optional<Realm> byPortalState(BlockState state) {
        if (state.getBlock() instanceof RealmPortalBlock portal) {
            return Optional.of(portal.realm());
        }
        return Optional.empty();
    }

    public String id() {
        return id;
    }

    public Text displayName() {
        return Text.translatableWithFallback("realm." + Multiverse.MOD_ID + "." + id, displayName);
    }

    public String fallbackName() {
        return displayName;
    }

    public RegistryKey<World> worldKey() {
        return worldKey;
    }

    public TagKey<Block> frameTag() {
        return frameTag;
    }

    public Block defaultFrame() {
        return defaultFrame;
    }

    public Block portalBlock() {
        return ModPortals.get(this);
    }

    public int particleColor() {
        return particleColor;
    }

    public Identifier baseBlockId() {
        return baseBlockId;
    }

    public boolean isFrame(BlockState state) {
        return state.isIn(frameTag);
    }
}
