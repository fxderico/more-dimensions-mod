package dev.fxderico.multiverse;

import dev.fxderico.multiverse.command.MultiverseCommand;
import dev.fxderico.multiverse.portal.PortalIgnition;
import dev.fxderico.multiverse.portal.TravelMemory;
import dev.fxderico.multiverse.registry.Manifest;
import dev.fxderico.multiverse.registry.ModBlocks;
import dev.fxderico.multiverse.registry.ModEntities;
import dev.fxderico.multiverse.registry.ModItemGroups;
import dev.fxderico.multiverse.registry.ModItems;
import dev.fxderico.multiverse.registry.ModPortals;
import dev.fxderico.multiverse.world.AetherVoid;
import dev.fxderico.multiverse.world.BeaconEffects;
import net.fabricmc.api.ModInitializer;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class Multiverse implements ModInitializer {
    public static final String MOD_ID = "multiverse";
    public static final Logger LOGGER = LoggerFactory.getLogger("Project: Multiverse");

    public static Identifier id(String path) {
        return Identifier.of(MOD_ID, path);
    }

    @Override
    public void onInitialize() {
        Manifest.load();
        ModBlocks.register();
        ModPortals.register();
        ModItems.register();
        ModEntities.register();
        ModItemGroups.register();
        TravelMemory.register();
        PortalIgnition.register();
        AetherVoid.register();
        BeaconEffects.register();
        MultiverseCommand.register();
        LOGGER.info("Project: Multiverse loaded with {} realms", dev.fxderico.multiverse.realm.Realm.all().size());
    }
}
