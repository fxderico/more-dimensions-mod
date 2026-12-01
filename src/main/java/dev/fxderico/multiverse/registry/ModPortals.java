package dev.fxderico.multiverse.registry;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.block.RealmPortalBlock;
import dev.fxderico.multiverse.realm.Realm;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.MapColor;
import net.minecraft.block.piston.PistonBehavior;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.util.Identifier;
import net.minecraft.world.poi.PointOfInterestType;
import net.fabricmc.fabric.api.object.builder.v1.world.poi.PointOfInterestHelper;

public final class ModPortals {
    private static final Map<String, Block> PORTALS = new HashMap<>();
    public static RegistryKey<PointOfInterestType> POI_KEY;

    private ModPortals() {
    }

    public static void register() {
        for (Realm realm : Realm.all()) {
            Identifier id = Multiverse.id(realm.id() + "_portal");
            RegistryKey<Block> key = RegistryKey.of(RegistryKeys.BLOCK, id);
            AbstractBlock.Settings settings = AbstractBlock.Settings.create()
                    .registryKey(key)
                    .mapColor(MapColor.PURPLE)
                    .noCollision()
                    .strength(-1.0F)
                    .sounds(BlockSoundGroup.GLASS)
                    .luminance(state -> 11)
                    .pistonBehavior(PistonBehavior.BLOCK);
            Block block = Registry.register(Registries.BLOCK, id, new RealmPortalBlock(realm, settings));
            PORTALS.put(realm.id(), block);
        }
        Identifier poiId = Multiverse.id("realm_portal");
        java.util.List<net.minecraft.block.BlockState> states = new java.util.ArrayList<>();
        PORTALS.values().forEach(b -> states.addAll(b.getStateManager().getStates()));
        PointOfInterestHelper.register(poiId, 0, 1, states);
        POI_KEY = RegistryKey.of(RegistryKeys.POINT_OF_INTEREST_TYPE, poiId);
    }

    public static Block get(Realm realm) {
        return PORTALS.get(realm.id());
    }

    public static Iterable<Block> all() {
        return PORTALS.values();
    }
}
