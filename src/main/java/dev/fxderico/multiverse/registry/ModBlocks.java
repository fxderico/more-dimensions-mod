package dev.fxderico.multiverse.registry;

import dev.fxderico.multiverse.Multiverse;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.AmethystClusterBlock;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.ExperienceDroppingBlock;
import net.minecraft.block.PillarBlock;
import net.minecraft.block.SlabBlock;
import net.minecraft.block.StairsBlock;
import net.minecraft.block.TransparentBlock;
import net.minecraft.block.UntintedParticleLeavesBlock;
import net.minecraft.block.piston.PistonBehavior;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.intprovider.UniformIntProvider;

/** Registers every block listed in the manifest together with its block item. */
public final class ModBlocks {
    private static final Map<String, Block> BLOCKS = new LinkedHashMap<>();

    private ModBlocks() {
    }

    public static void register() {
        for (Manifest.BlockEntry e : Manifest.blocks()) {
            Block block = add(e.id(), settings -> create(e, settings), baseSettings(e));
            if (e.stairsSlab()) {
                add(e.id() + "_stairs", s -> new StairsBlock(block.getDefaultState(), s), AbstractBlock.Settings.copyShallow(block));
                add(e.id() + "_slab", SlabBlock::new, AbstractBlock.Settings.copyShallow(block));
            }
        }
    }

    private static Block add(String path, java.util.function.Function<AbstractBlock.Settings, Block> factory, AbstractBlock.Settings settings) {
        Identifier id = Multiverse.id(path);
        RegistryKey<Block> key = RegistryKey.of(RegistryKeys.BLOCK, id);
        Block block = Registry.register(Registries.BLOCK, id, factory.apply(settings.registryKey(key)));
        BLOCKS.put(path, block);
        RegistryKey<Item> itemKey = RegistryKey.of(RegistryKeys.ITEM, id);
        Registry.register(Registries.ITEM, id, new BlockItem(block, new Item.Settings().registryKey(itemKey).useBlockPrefixedTranslationKey()));
        return block;
    }

    private static Block create(Manifest.BlockEntry e, AbstractBlock.Settings settings) {
        return switch (e.kind()) {
            case "ore" -> new ExperienceDroppingBlock(UniformIntProvider.create(1, 4), settings);
            case "log", "pillar" -> new PillarBlock(settings);
            case "leaves" -> new UntintedParticleLeavesBlock(0.0F, ParticleTypes.CHERRY_LEAVES, settings);
            case "glass" -> new TransparentBlock(settings);
            case "cluster" -> new AmethystClusterBlock(7.0F, 10.0F, settings);
            default -> new Block(settings);
        };
    }

    private static boolean never(BlockState state, net.minecraft.world.BlockView world, net.minecraft.util.math.BlockPos pos) {
        return false;
    }

    private static AbstractBlock.Settings baseSettings(Manifest.BlockEntry e) {
        AbstractBlock.Settings s = AbstractBlock.Settings.create();
        final int light = e.light();
        switch (e.kind()) {
            case "stone" -> s.strength(1.5F, 6.0F).sounds(BlockSoundGroup.STONE).requiresTool();
            case "bricks", "comb", "polished", "pillar" -> s.strength(1.8F, 6.0F).sounds(BlockSoundGroup.STONE).requiresTool();
            case "ore" -> s.strength(3.0F, 3.0F).sounds(BlockSoundGroup.STONE).requiresTool();
            case "gem" -> s.strength(5.0F, 6.0F).sounds(BlockSoundGroup.METAL).requiresTool();
            case "soil" -> s.strength(0.5F).sounds(BlockSoundGroup.GRAVEL);
            case "grass" -> s.strength(0.6F).sounds(BlockSoundGroup.GRASS);
            case "log" -> s.strength(2.0F).sounds(BlockSoundGroup.WOOD).burnable();
            case "planks" -> s.strength(2.0F, 3.0F).sounds(BlockSoundGroup.WOOD).burnable();
            case "leaves" -> s.strength(0.2F).sounds(BlockSoundGroup.GRASS).nonOpaque().burnable()
                    .allowsSpawning((state, world, pos, type) -> false).suffocates(ModBlocks::never).blockVision(ModBlocks::never);
            case "glow" -> s.strength(0.6F).sounds(BlockSoundGroup.SHROOMLIGHT).luminance(state -> light);
            case "lamp" -> s.strength(0.4F).sounds(BlockSoundGroup.GLASS).luminance(state -> light);
            case "glass" -> s.strength(0.3F).sounds(BlockSoundGroup.GLASS).nonOpaque()
                    .allowsSpawning((state, world, pos, type) -> false).solidBlock(ModBlocks::never)
                    .suffocates(ModBlocks::never).blockVision(ModBlocks::never);
            case "cluster" -> s.strength(1.5F).sounds(BlockSoundGroup.AMETHYST_CLUSTER).nonOpaque().requiresTool()
                    .luminance(state -> light).pistonBehavior(PistonBehavior.DESTROY);
            default -> throw new IllegalArgumentException("Unknown block kind " + e.kind());
        }
        return s;
    }

    public static Block get(String path) {
        Block b = BLOCKS.get(path);
        if (b == null) {
            throw new IllegalArgumentException("No such Multiverse block: " + path);
        }
        return b;
    }

    public static Map<String, Block> all() {
        return BLOCKS;
    }
}
