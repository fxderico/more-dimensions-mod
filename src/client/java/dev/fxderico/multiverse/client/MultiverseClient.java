package dev.fxderico.multiverse.client;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.registry.Manifest;
import dev.fxderico.multiverse.registry.ModBlocks;
import dev.fxderico.multiverse.registry.ModEntities;
import dev.fxderico.multiverse.registry.ModPortals;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.block.Block;
import net.minecraft.client.render.BlockRenderLayer;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.mob.MobEntity;

public class MultiverseClient implements ClientModInitializer {
    private static float shadowRadius(String id) {
        return switch (id) {
            case "zephyr" -> 0.6F;
            case "honey_golem", "glow_stag" -> 0.8F;
            case "frost_yeti" -> 0.9F;
            case "magma_hound", "sporeling", "sculk_stalker" -> 0.4F;
            case "nectar_wasp", "frost_hare" -> 0.3F;
            case "prism_moth" -> 0.15F;
            default -> 0.5F;
        };
    }

    @Override
    public void onInitializeClient() {
        Manifest.load();
        registerBlockLayers();
        for (String id : Manifest.mobs()) {
            EntityModelLayer layer = new EntityModelLayer(Multiverse.id(id), "main");
            EntityModelLayerRegistry.registerModelLayer(layer, () -> RealmEntityModel.createData(MobModelSpec.load(id)));
            EntityType<MobEntity> type = ModEntities.type(id);
            float shadow = shadowRadius(id);
            EntityRendererRegistry.register(type, context -> new RealmMobRenderer(context, layer, id, shadow));
        }
    }

    private static void registerBlockLayers() {
        for (Manifest.BlockEntry e : Manifest.blocks()) {
            Block block = ModBlocks.get(e.id());
            switch (e.kind()) {
                case "leaves", "cluster" -> BlockRenderLayerMap.putBlock(block, BlockRenderLayer.CUTOUT);
                case "glass" -> BlockRenderLayerMap.putBlock(block, BlockRenderLayer.TRANSLUCENT);
                default -> {
                }
            }
        }
        for (Block portal : ModPortals.all()) {
            BlockRenderLayerMap.putBlock(portal, BlockRenderLayer.TRANSLUCENT);
        }
    }
}
