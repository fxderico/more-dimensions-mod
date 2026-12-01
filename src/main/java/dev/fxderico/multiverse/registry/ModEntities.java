package dev.fxderico.multiverse.registry;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.entity.CrystalBeetleEntity;
import dev.fxderico.multiverse.entity.EmberWraithEntity;
import dev.fxderico.multiverse.entity.FrostHareEntity;
import dev.fxderico.multiverse.entity.FrostYetiEntity;
import dev.fxderico.multiverse.entity.GlowStagEntity;
import dev.fxderico.multiverse.entity.HoneyGolemEntity;
import dev.fxderico.multiverse.entity.JellyHopperEntity;
import dev.fxderico.multiverse.entity.MagmaHoundEntity;
import dev.fxderico.multiverse.entity.NectarWaspEntity;
import dev.fxderico.multiverse.entity.PrismMothEntity;
import dev.fxderico.multiverse.entity.SculkStalkerEntity;
import dev.fxderico.multiverse.entity.SkyMoaEntity;
import dev.fxderico.multiverse.entity.SporelingEntity;
import dev.fxderico.multiverse.entity.ZephyrEntity;
import java.util.LinkedHashMap;
import java.util.Map;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.block.BlockState;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.entity.SpawnLocationTypes;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.SpawnRestriction;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.item.Item;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.Difficulty;
import net.minecraft.world.Heightmap;
import net.minecraft.world.ServerWorldAccess;

public final class ModEntities {
    private static final Map<String, EntityType<?>> TYPES = new LinkedHashMap<>();
    private static final Map<String, Item> EGGS = new LinkedHashMap<>();

    private ModEntities() {
    }

    public static void register() {
        add("sky_moa", EntityType.Builder.create(SkyMoaEntity::new, SpawnGroup.CREATURE).dimensions(0.9F, 1.8F).maxTrackingRange(10),
                SkyMoaEntity.createAttributes());
        add("zephyr", EntityType.Builder.create(ZephyrEntity::new, SpawnGroup.MONSTER).dimensions(1.4F, 1.4F).maxTrackingRange(12),
                ZephyrEntity.createAttributes());
        add("honey_golem", EntityType.Builder.create(HoneyGolemEntity::new, SpawnGroup.CREATURE).dimensions(1.4F, 2.3F).maxTrackingRange(10),
                HoneyGolemEntity.createAttributes());
        add("magma_hound", EntityType.Builder.create(MagmaHoundEntity::new, SpawnGroup.MONSTER).dimensions(0.7F, 0.9F).makeFireImmune().maxTrackingRange(8),
                MagmaHoundEntity.createAttributes());
        add("sporeling", EntityType.Builder.create(SporelingEntity::new, SpawnGroup.MONSTER).dimensions(0.7F, 1.5F).maxTrackingRange(8),
                SporelingEntity.createAttributes());
        add("sculk_stalker", EntityType.Builder.create(SculkStalkerEntity::new, SpawnGroup.MONSTER).dimensions(0.7F, 2.2F).maxTrackingRange(10),
                SculkStalkerEntity.createAttributes());
        add("frost_yeti", EntityType.Builder.create(FrostYetiEntity::new, SpawnGroup.MONSTER).dimensions(1.5F, 2.7F).maxTrackingRange(10),
                FrostYetiEntity.createAttributes());
        add("crystal_beetle", EntityType.Builder.create(CrystalBeetleEntity::new, SpawnGroup.MONSTER).dimensions(1.1F, 0.7F).maxTrackingRange(8),
                CrystalBeetleEntity.createAttributes());
        add("jelly_hopper", EntityType.Builder.create(JellyHopperEntity::new, SpawnGroup.MONSTER).dimensions(0.9F, 0.8F).maxTrackingRange(8),
                JellyHopperEntity.createAttributes());
        add("nectar_wasp", EntityType.Builder.create(NectarWaspEntity::new, SpawnGroup.CREATURE).dimensions(0.7F, 0.7F).maxTrackingRange(8),
                NectarWaspEntity.createAttributes());
        add("glow_stag", EntityType.Builder.create(GlowStagEntity::new, SpawnGroup.CREATURE).dimensions(0.9F, 1.7F).maxTrackingRange(10),
                GlowStagEntity.createAttributes());
        add("ember_wraith", EntityType.Builder.create(EmberWraithEntity::new, SpawnGroup.MONSTER).dimensions(1.0F, 1.2F).makeFireImmune().maxTrackingRange(12),
                EmberWraithEntity.createAttributes());
        add("prism_moth", EntityType.Builder.create(PrismMothEntity::new, SpawnGroup.AMBIENT).dimensions(0.6F, 0.5F).maxTrackingRange(8),
                PrismMothEntity.createAttributes());
        add("frost_hare", EntityType.Builder.create(FrostHareEntity::new, SpawnGroup.CREATURE).dimensions(0.5F, 0.55F).maxTrackingRange(8),
                FrostHareEntity.createAttributes());

        restrict("sky_moa", SpawnLocationTypes.ON_GROUND, Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, ModEntities::canSpawnOnGround);
        restrict("zephyr", SpawnLocationTypes.UNRESTRICTED, Heightmap.Type.MOTION_BLOCKING, ModEntities::canSpawnInAir);
        restrict("nectar_wasp", SpawnLocationTypes.ON_GROUND, Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, ModEntities::canSpawnOnGround);
        restrict("glow_stag", SpawnLocationTypes.ON_GROUND, Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, ModEntities::canSpawnOnGround);
        restrict("ember_wraith", SpawnLocationTypes.UNRESTRICTED, Heightmap.Type.MOTION_BLOCKING, ModEntities::canSpawnInAir);
        restrict("prism_moth", SpawnLocationTypes.UNRESTRICTED, Heightmap.Type.MOTION_BLOCKING, ModEntities::canSpawnAmbient);
        restrict("frost_hare", SpawnLocationTypes.ON_GROUND, Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, ModEntities::canSpawnOnGround);
        restrict("honey_golem", SpawnLocationTypes.ON_GROUND, Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, ModEntities::canSpawnOnGround);
        for (String hostile : new String[]{"magma_hound", "sporeling", "sculk_stalker", "frost_yeti", "crystal_beetle", "jelly_hopper"}) {
            restrict(hostile, SpawnLocationTypes.ON_GROUND, Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, ModEntities::canSpawnHostile);
        }

        for (String id : Manifest.mobs()) {
            Identifier eggId = Multiverse.id(id + "_spawn_egg");
            RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, eggId);
            Item egg = Registry.register(Registries.ITEM, eggId, new SpawnEggItem(new Item.Settings().registryKey(key).spawnEgg(type(id))));
            EGGS.put(id, egg);
        }
    }

    private static <T extends MobEntity> void add(String id, EntityType.Builder<T> builder, DefaultAttributeContainer.Builder attributes) {
        RegistryKey<EntityType<?>> key = RegistryKey.of(RegistryKeys.ENTITY_TYPE, Multiverse.id(id));
        EntityType<T> type = Registry.register(Registries.ENTITY_TYPE, key, builder.build(key));
        TYPES.put(id, type);
        FabricDefaultAttributeRegistry.register(castLiving(type), attributes);
    }

    @SuppressWarnings("unchecked")
    private static <T extends MobEntity> EntityType<? extends net.minecraft.entity.LivingEntity> castLiving(EntityType<T> type) {
        return (EntityType<? extends net.minecraft.entity.LivingEntity>) type;
    }

    @SuppressWarnings("unchecked")
    private static void restrict(String id, net.minecraft.entity.SpawnLocation location, Heightmap.Type heightmap,
                                 SpawnRestriction.SpawnPredicate<? extends MobEntity> predicate) {
        EntityType<MobEntity> type = (EntityType<MobEntity>) TYPES.get(id);
        SpawnRestriction.register(type, location, heightmap, (SpawnRestriction.SpawnPredicate<MobEntity>) predicate);
    }

    private static boolean canSpawnOnGround(EntityType<? extends MobEntity> type, ServerWorldAccess world, SpawnReason reason, BlockPos pos, Random random) {
        BlockPos below = pos.down();
        return reason == SpawnReason.SPAWNER || world.getBlockState(below).allowsSpawning(world, below, type);
    }

    private static boolean canSpawnInAir(EntityType<? extends MobEntity> type, ServerWorldAccess world, SpawnReason reason, BlockPos pos, Random random) {
        return world.getDifficulty() != Difficulty.PEACEFUL && world.getBlockState(pos).isAir() && random.nextInt(3) == 0;
    }

    private static boolean canSpawnAmbient(EntityType<? extends MobEntity> type, ServerWorldAccess world, SpawnReason reason, BlockPos pos, Random random) {
        return world.getBlockState(pos).isAir() && random.nextInt(2) == 0;
    }

    private static boolean canSpawnHostile(EntityType<? extends MobEntity> type, ServerWorldAccess world, SpawnReason reason, BlockPos pos, Random random) {
        if (world.getDifficulty() == Difficulty.PEACEFUL) {
            return false;
        }
        BlockState below = world.getBlockState(pos.down());
        return reason == SpawnReason.SPAWNER || (below.allowsSpawning(world, pos.down(), type) && world.getBlockState(pos).getFluidState().isEmpty());
    }

    @SuppressWarnings("unchecked")
    public static <T extends net.minecraft.entity.Entity> EntityType<T> type(String id) {
        return (EntityType<T>) TYPES.get(id);
    }

    public static Item spawnEgg(String id) {
        return EGGS.get(id);
    }
}
