package dev.fxderico.multiverse.registry;

import dev.fxderico.multiverse.Multiverse;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.component.type.FoodComponent;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.util.Identifier;

public final class ModItems {
    private static final Map<String, Item> ITEMS = new LinkedHashMap<>();

    private ModItems() {
    }

    public static void register() {
        for (String id : Manifest.items()) {
            Item.Settings settings = new Item.Settings();
            if (id.equals("honey_tart")) {
                settings = settings.food(new FoodComponent.Builder().nutrition(7).saturationModifier(0.8F).build());
            }
            if (id.equals("cinder_shard") || id.equals("hound_fang")) {
                settings = settings.fireproof();
            }
            ITEMS.put(id, add(id, settings));
        }
    }

    private static Item add(String path, Item.Settings settings) {
        Identifier id = Multiverse.id(path);
        RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, id);
        return Registry.register(Registries.ITEM, id, new Item(settings.registryKey(key)));
    }

    public static Item get(String path) {
        Item i = ITEMS.get(path);
        if (i == null) {
            throw new IllegalArgumentException("No such Multiverse item: " + path);
        }
        return i;
    }
}
