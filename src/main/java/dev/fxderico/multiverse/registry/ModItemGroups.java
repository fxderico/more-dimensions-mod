package dev.fxderico.multiverse.registry;

import dev.fxderico.multiverse.Multiverse;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.text.Text;

public final class ModItemGroups {
    private ModItemGroups() {
    }

    public static void register() {
        Registry.register(Registries.ITEM_GROUP, RegistryKey.of(RegistryKeys.ITEM_GROUP, Multiverse.id("main")),
                FabricItemGroup.builder()
                        .icon(() -> new ItemStack(ModBlocks.get("amber_block")))
                        .displayName(Text.translatable("itemGroup.multiverse.main"))
                        .entries((context, entries) -> {
                            for (var block : ModBlocks.all().values()) {
                                entries.add(block);
                            }
                            for (String id : Manifest.items()) {
                                entries.add(ModItems.get(id));
                            }
                            entries.add(Items.FLINT_AND_STEEL);
                        })
                        .build());
        Registry.register(Registries.ITEM_GROUP, RegistryKey.of(RegistryKeys.ITEM_GROUP, Multiverse.id("mobs")),
                FabricItemGroup.builder()
                        .icon(() -> new ItemStack(ModEntities.spawnEgg("honey_golem")))
                        .displayName(Text.translatable("itemGroup.multiverse.mobs"))
                        .entries((context, entries) -> {
                            for (String id : Manifest.mobs()) {
                                entries.add(ModEntities.spawnEgg(id));
                            }
                        })
                        .build());
    }
}
