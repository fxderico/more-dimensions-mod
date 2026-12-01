package dev.fxderico.multiverse.gametest;

import dev.fxderico.multiverse.portal.PortalBuilder;
import dev.fxderico.multiverse.portal.PortalFrame;
import dev.fxderico.multiverse.portal.TravelMemory;
import dev.fxderico.multiverse.realm.Realm;
import dev.fxderico.multiverse.registry.Manifest;
import dev.fxderico.multiverse.registry.ModBlocks;
import dev.fxderico.multiverse.registry.ModEntities;
import dev.fxderico.multiverse.registry.ModPortals;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestClientWorldContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.Identifier;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import net.minecraft.registry.Registries;
import net.minecraft.world.Difficulty;
import net.minecraft.world.GameMode;
import net.minecraft.world.World;
import net.minecraft.world.poi.PointOfInterestStorage;

/**
 * Plays the mod in a real client: lights a frame with flint and steel, walks a player through the
 * whole chain of realms and back, and renders every mob and block for the screenshots.
 */
public class MultiverseClientGameTest implements FabricClientGameTest {
    private static final List<String> CHAIN = List.of("honey", "magma", "frozen", "warden", "mushroom");
    private static final List<String> SECOND_CHAIN = List.of("crystal", "slime");
    private static final List<String> ORE_CHAIN_A = List.of("coal", "iron", "copper", "gold");
    private static final List<String> ORE_CHAIN_B = List.of("redstone", "lapis", "diamond", "emerald");
    private static final int DIAMONDS = 7;
    private static TestClientWorldContext clientWorld;

    @Override
    public void runTest(ClientGameTestContext context) {
        try (TestSingleplayerContext singleplayer = context.worldBuilder().create()) {
            TestServerContext server = singleplayer.getServer();
            clientWorld = singleplayer.getClientWorld();
            clientWorld.waitForChunksRender();
            server.runOnServer(srv -> {
                ServerPlayerEntity player = player(srv);
                player.changeGameMode(GameMode.CREATIVE);
                player.getInventory().setStack(20, new ItemStack(Items.DIAMOND, DIAMONDS));
                check(player.getInventory().count(Items.DIAMOND) == DIAMONDS, "inventory prepared with " + DIAMONDS + " diamonds");
            });

            BlockPos lit = lightWithFlintAndSteel(server);
            context.waitTicks(10);
            context.takeScreenshot("portal-lit-honey");

            runChain(context, server, CHAIN, lit);
            server.runOnServer(srv -> check(countPortalBlocks(srv.getOverworld(), Realm.byId("honey").orElseThrow()) == 6,
                    "overworld honey portal not duplicated"));

            fallOutOfTheAether(context, server);
            runChain(context, server, SECOND_CHAIN, null);
            runChain(context, server, ORE_CHAIN_A, null);
            runChain(context, server, ORE_CHAIN_B, null);

            server.runOnServer(srv -> {
                ServerPlayerEntity player = player(srv);
                check(player.getInventory().count(Items.DIAMOND) == DIAMONDS, "inventory kept through everything");
                check(TravelMemory.stackOf(player).isEmpty(), "travel memory is empty at the end");
            });

            checkMobAi(context, server);
            checkNaturalSpawns(context, server);
            showMobs(context, server);
            showBlocks(context, server);
        }
    }

    // ------------------------------------------------------------------ portals

    /** Walks forward through every realm in the list, then back through them all to where it started. */
    private static void runChain(ClientGameTestContext context, TestServerContext server, List<String> chain, BlockPos lit) {
        for (int i = 0; i < chain.size(); i++) {
            travelForward(context, server, chain.get(i), i == 0 ? lit : null);
            clientWorld.waitForChunksRender();
            context.takeScreenshot("arrived-" + chain.get(i));
        }
        for (int i = chain.size() - 1; i >= 0; i--) {
            RegistryKey<World> expected = i == 0 ? World.OVERWORLD : realmKey(chain.get(i - 1));
            travelBack(context, server, chain.get(i), expected);
        }
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            check(player.getEntityWorld().getRegistryKey().equals(World.OVERWORLD), "back in the overworld after " + chain);
            check(player.getInventory().count(Items.DIAMOND) == DIAMONDS, "inventory kept after " + chain);
            check(TravelMemory.stackOf(player).isEmpty(), "travel memory is empty after " + chain);
            for (String realm : chain) {
                Realm r = Realm.byId(realm).orElseThrow();
                check(countPortalBlocks(srv.getWorld(r.worldKey()), r) == 6, realm + " has exactly one portal in its own dimension, no duplicates");
            }
        });
    }

    /** The Aether has no void: falling out of it must put the player back where they came from, slowly. */
    private static void fallOutOfTheAether(ClientGameTestContext context, TestServerContext server) {
        travelForward(context, server, "aether", null);
        clientWorld.waitForChunksRender();
        context.takeScreenshot("arrived-aether");
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = player.getEntityWorld();
            player.teleport(world, player.getX() + 8, -60.0, player.getZ() + 8, Set.of(), player.getYaw(), 0.0F, false);
        });
        context.waitFor(client -> client.world != null && client.world.getRegistryKey().equals(World.OVERWORLD), 900);
        context.waitTicks(10);
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            check(player.getEntityWorld().getRegistryKey().equals(World.OVERWORLD), "falling out of the Aether returns to the overworld");
            check(player.hasStatusEffect(net.minecraft.entity.effect.StatusEffects.SLOW_FALLING), "and grants slow falling");
            check(TravelMemory.stackOf(player).isEmpty(), "and clears the travel memory");
            player.removeStatusEffect(net.minecraft.entity.effect.StatusEffects.SLOW_FALLING);
            BlockPos safe = PortalBuilder.safeSpot(player.getEntityWorld(), player.getBlockX(), player.getBlockZ(), -60);
            player.teleport(player.getEntityWorld(), safe.getX() + 0.5, safe.getY(), safe.getZ() + 0.5, Set.of(), 0.0F, 0.0F, false);
            player.fallDistance = 0;
        });
        context.waitTicks(20);
    }

    /** Returns the lower left interior block of the portal that was lit with flint and steel. */
    private static BlockPos lightWithFlintAndSteel(TestServerContext server) {
        return server.computeOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = player.getEntityWorld();
            BlockPos base = player.getBlockPos().add(6, 0, 0);
            for (int a = 0; a < 4; a++) {
                for (int y = 0; y < 5; y++) {
                    if (a == 0 || a == 3 || y == 0 || y == 4) {
                        world.setBlockState(base.add(a, y, 0), Blocks.HONEY_BLOCK.getDefaultState());
                    } else {
                        world.setBlockState(base.add(a, y, 0), Blocks.AIR.getDefaultState());
                    }
                }
            }
            player.setStackInHand(Hand.MAIN_HAND, new ItemStack(Items.FLINT_AND_STEEL));
            BlockPos clicked = base.add(1, 0, 0);
            BlockHitResult hit = new BlockHitResult(Vec3d.ofCenter(clicked).add(0, 0.5, 0), Direction.UP, clicked, false);
            ActionResult result = UseBlockCallback.EVENT.invoker().interact(player, world, Hand.MAIN_HAND, hit);
            check(result.isAccepted(), "flint and steel on a honey frame is accepted");
            Block portal = Realm.byId("honey").orElseThrow().portalBlock();
            check(world.getBlockState(base.add(1, 1, 0)).isOf(portal) && world.getBlockState(base.add(2, 3, 0)).isOf(portal),
                    "the honey frame is filled with portal blocks");
            player.setStackInHand(Hand.MAIN_HAND, ItemStack.EMPTY);

            BlockPos bad = player.getBlockPos().add(-8, 0, 0);
            for (int a = 0; a < 4; a++) {
                for (int y = 0; y < 5; y++) {
                    boolean edge = a == 0 || a == 3 || y == 0 || y == 4;
                    world.setBlockState(bad.add(a, y, 0), edge ? Blocks.MAGMA_BLOCK.getDefaultState() : Blocks.AIR.getDefaultState());
                }
            }
            world.setBlockState(bad.add(3, 2, 0), Blocks.STONE.getDefaultState());
            player.setStackInHand(Hand.MAIN_HAND, new ItemStack(Items.FLINT_AND_STEEL));
            BlockPos badClick = bad.add(1, 0, 0);
            UseBlockCallback.EVENT.invoker().interact(player, world, Hand.MAIN_HAND,
                    new BlockHitResult(Vec3d.ofCenter(badClick).add(0, 0.5, 0), Direction.UP, badClick, false));
            check(!world.getBlockState(bad.add(1, 1, 0)).isOf(Realm.byId("magma").orElseThrow().portalBlock()),
                    "a broken frame does not light");
            player.setStackInHand(Hand.MAIN_HAND, ItemStack.EMPTY);
            return base.add(1, 1, 0);
        });
    }

    private static void travelForward(ClientGameTestContext context, TestServerContext server, String realmId, BlockPos existingPortal) {
        Realm realm = Realm.byId(realmId).orElseThrow();
        float[] yaw = new float[1];
        stepOut(context, server);
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = player.getEntityWorld();
            BlockPos lowerLeft = existingPortal;
            if (lowerLeft == null) {
                PortalFrame frame = PortalBuilder.create(world, realm, player.getBlockPos().add(5, 0, 0), Direction.Axis.X);
                check(frame.isValid(), "built a " + realmId + " portal at " + frame.lowerLeft().toShortString() + " in "
                        + world.getRegistryKey().getValue() + " (player at " + player.getBlockPos().toShortString() + "), portals now: "
                        + describePortals(world, player.getBlockPos()));
                lowerLeft = frame.lowerLeft();
            }
            yaw[0] = 90.0F;
            enter(player, world, lowerLeft, yaw[0]);
        });
        context.waitFor(client -> client.world != null && client.world.getRegistryKey().equals(realm.worldKey()), 900);
        context.waitTicks(10);
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            check(player.getEntityWorld().getRegistryKey().equals(realm.worldKey()), "arrived in " + realmId + " at "
                    + player.getBlockPos().toShortString() + ", portals: " + describePortals(player.getEntityWorld(), player.getBlockPos()));
            check(insidePortal(player, realm), "arrived inside a " + realmId + " portal");
            check(Math.abs(wrapDegrees(player.getYaw() - yaw[0])) < 1.5F, "rotation kept entering " + realmId);
            check(player.getInventory().count(Items.DIAMOND) == DIAMONDS, "inventory kept entering " + realmId + " (has "
                    + player.getInventory().count(Items.DIAMOND) + ")");
        });
    }

    private static void travelBack(ClientGameTestContext context, TestServerContext server, String leaving, RegistryKey<World> expected) {
        Realm realm = Realm.byId(leaving).orElseThrow();
        stepOut(context, server);
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = player.getEntityWorld();
            BlockPos portal = findPortal(world, realm, player.getBlockPos());
            check(portal != null, "found the existing " + leaving + " portal to go back through (player at " + player.getBlockPos().toShortString()
                    + " in " + world.getRegistryKey().getValue() + ", portals nearby: " + describePortals(world, player.getBlockPos()) + ")");
            PortalFrame frame = PortalFrame.detect(world, portal, world.getBlockState(portal).get(net.minecraft.state.property.Properties.HORIZONTAL_AXIS), realm);
            enter(player, world, frame.lowerLeft(), player.getYaw());
        });
        context.waitFor(client -> client.world != null && client.world.getRegistryKey().equals(expected), 900);
        context.waitTicks(10);
        server.runOnServer(srv -> check(player(srv).getEntityWorld().getRegistryKey().equals(expected),
                "left " + leaving + " for " + expected.getValue()));
    }

    /** Like vanilla, a portal only works again once the player has left every portal and the short cooldown ran out. */
    private static void stepOut(ClientGameTestContext context, TestServerContext server) {
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = player.getEntityWorld();
            BlockPos away = PortalBuilder.safeSpot(world, player.getBlockX() + 6, player.getBlockZ() + 6, player.getBlockY());
            player.teleport(world, away.getX() + 0.5, away.getY(), away.getZ() + 0.5, Set.of(), player.getYaw(), player.getPitch(), false);
        });
        context.waitTicks(30);
    }

    private static void enter(ServerPlayerEntity player, ServerWorld world, BlockPos lowerLeft, float yaw) {
        BlockState state = world.getBlockState(lowerLeft);
        boolean x = state.contains(net.minecraft.state.property.Properties.HORIZONTAL_AXIS)
                ? state.get(net.minecraft.state.property.Properties.HORIZONTAL_AXIS) == Direction.Axis.X : true;
        double px = lowerLeft.getX() + (x ? 1.0 : 0.5);
        double pz = lowerLeft.getZ() + (x ? 0.5 : 1.0);
        player.teleport(world, px, lowerLeft.getY(), pz, Set.of(), yaw, 0.0F, false);
    }

    private static BlockPos findPortal(ServerWorld world, Realm realm, BlockPos around) {
        PointOfInterestStorage storage = world.getPointOfInterestStorage();
        storage.preloadChunks(world, around, 128);
        return storage.getInSquare(t -> t.matchesKey(ModPortals.POI_KEY), around, 128, PointOfInterestStorage.OccupationStatus.ANY)
                .map(poi -> poi.getPos())
                .filter(pos -> world.getBlockState(pos).isOf(realm.portalBlock()))
                .min(java.util.Comparator.comparingDouble(pos -> pos.getSquaredDistance(around)))
                .orElse(null);
    }

    private static String describePortals(ServerWorld world, BlockPos around) {
        PointOfInterestStorage storage = world.getPointOfInterestStorage();
        storage.preloadChunks(world, around, 256);
        java.util.Map<String, java.util.List<String>> byType = new java.util.TreeMap<>();
        storage.getInSquare(t -> t.matchesKey(ModPortals.POI_KEY), around, 256, PointOfInterestStorage.OccupationStatus.ANY)
                .forEach(poi -> byType.computeIfAbsent(world.getBlockState(poi.getPos()).getBlock().getTranslationKey(), k -> new java.util.ArrayList<>())
                        .add(poi.getPos().toShortString()));
        StringBuilder out = new StringBuilder();
        byType.forEach((type, list) -> out.append(type).append(" x").append(list.size()).append(" first ").append(list.get(0)).append("; "));
        return out.toString();
    }

    private static int countPortalBlocks(ServerWorld world, Realm realm) {
        PointOfInterestStorage storage = world.getPointOfInterestStorage();
        storage.preloadChunks(world, BlockPos.ORIGIN, 256);
        return (int) storage.getInSquare(t -> t.matchesKey(ModPortals.POI_KEY), BlockPos.ORIGIN, 256, PointOfInterestStorage.OccupationStatus.ANY)
                .map(poi -> poi.getPos())
                .filter(pos -> world.getBlockState(pos).isOf(realm.portalBlock()))
                .count();
    }

    private static boolean insidePortal(ServerPlayerEntity player, Realm realm) {
        ServerWorld world = player.getEntityWorld();
        BlockPos pos = player.getBlockPos();
        return world.getBlockState(pos).isOf(realm.portalBlock()) || world.getBlockState(pos.up()).isOf(realm.portalBlock())
                || world.getBlockState(pos.down()).isOf(realm.portalBlock());
    }

    // ------------------------------------------------------------------ mob AI

    /** Spawns every mob with its AI on and checks that each one actually gets up and moves. */
    private static void checkMobAi(ClientGameTestContext context, TestServerContext server) {
        List<String> ids = Manifest.mobs();
        Map<String, Vec3d> start = server.computeOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = srv.getOverworld();
            BlockPos stage = PortalBuilder.safeSpot(world, 8000, 8000, -60);
            player.teleport(world, stage.getX() + 0.5, stage.getY(), stage.getZ() + 0.5, Set.of(), 0.0F, 0.0F, false);
            Map<String, Vec3d> out = new java.util.HashMap<>();
            for (int i = 0; i < ids.size(); i++) {
                Entity entity = ModEntities.type(ids.get(i)).create(world, SpawnReason.COMMAND);
                double x = stage.getX() + 0.5 + (i % 5) * 6 - 12;
                double z = stage.getZ() + 0.5 + 10 + (i / 5) * 6;
                entity.refreshPositionAndAngles(x, stage.getY() + 1, z, 0.0F, 0.0F);
                if (entity instanceof MobEntity mob) {
                    mob.setPersistent();
                }
                entity.addCommandTag("ai_" + ids.get(i));
                world.spawnEntity(entity);
                out.put(ids.get(i), new Vec3d(x, stage.getY() + 1, z));
            }
            return out;
        });
        context.waitTicks(600);
        server.runOnServer(srv -> {
            ServerWorld world = srv.getOverworld();
            for (String id : ids) {
                Entity found = null;
                for (Entity e : world.iterateEntities()) {
                    if (e.getCommandTags().contains("ai_" + id)) {
                        found = e;
                    }
                }
                check(found != null && found.isAlive(), id + " is still alive after 600 ticks");
                double moved = found.getEntityPos().distanceTo(start.get(id));
                System.out.println("[multiverse-gametest] ai " + id + " moved " + String.format("%.1f", moved) + " blocks");
                check(moved > 1.0, id + " moves around on its own (moved " + String.format("%.1f", moved) + ")");
                found.discard();
            }
        });
    }

    // ------------------------------------------------------------------ natural spawning

    /** Vanilla species that are native to a realm and may spawn there next to the Multiverse mobs. */
    private static final Map<String, Set<String>> NATIVE_VANILLA = Map.of(
            "aether", Set.of(),
            "honey", Set.of("bee"),
            "magma", Set.of("strider", "magma_cube", "blaze", "zombified_piglin"),  // piglins only ride striders
            "mushroom", Set.of("mooshroom"),
            "warden", Set.of("warden"),
            "frozen", Set.of("stray", "polar_bear", "rabbit"),
            "crystal", Set.of("glow_squid"),
            "slime", Set.of("slime", "frog"));

    /**
     * Parks the player in every realm and waits for mobs to spawn on their own. At least one of our
     * mobs has to show up, and nothing from outside the realm's own cast may.
     */
    private static void checkNaturalSpawns(ClientGameTestContext context, TestServerContext server) {
        // The gametest world switches mob spawning off to stay deterministic, so turn it back on for this part.
        server.runCommand("gamerule spawn_mobs true");
        server.runOnServer(srv -> srv.setDifficulty(Difficulty.NORMAL, true));
        for (Realm realm : Realm.all()) {
            server.runOnServer(srv -> {
                ServerPlayerEntity player = player(srv);
                ServerWorld world = srv.getWorld(realm.worldKey());
                BlockPos spot = PortalBuilder.safeSpot(world, 300, 300, world.getSeaLevel() + 4);
                player.teleport(world, spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, Set.of(), 0.0F, 0.0F, false);
            });
            context.waitTicks(100);
            List<String> found = List.of();
            for (int attempt = 0; attempt < 25; attempt++) {
                found = server.computeOnServer(srv -> mobsIn(srv.getWorld(realm.worldKey())));
                if (found.stream().anyMatch(id -> id.startsWith("multiverse:"))) {
                    break;
                }
                context.waitTicks(60);
            }
            List<String> mobs = found;
            System.out.println("[multiverse-gametest] spawned in " + realm.id() + ": " + new java.util.TreeMap<>(mobs.stream().collect(java.util.stream.Collectors.groupingBy(id -> id, java.util.stream.Collectors.counting()))));
            check(mobs.stream().anyMatch(id -> id.startsWith("multiverse:")), "a Multiverse mob spawned naturally in " + realm.id());
            Set<String> allowed = NATIVE_VANILLA.getOrDefault(realm.id(), Set.of());
            for (String id : new java.util.TreeSet<>(mobs)) {
                boolean ours = id.startsWith("multiverse:");
                boolean native_ = id.startsWith("minecraft:") && allowed.contains(id.substring("minecraft:".length()));
                check(ours || native_, id + " is allowed in " + realm.id());
            }
        }
        server.runOnServer(srv -> {
            ServerWorld overworld = srv.getOverworld();
            BlockPos safe = PortalBuilder.safeSpot(overworld, 0, 0, -60);
            player(srv).teleport(overworld, safe.getX() + 0.5, safe.getY(), safe.getZ() + 0.5, Set.of(), 0.0F, 0.0F, false);
        });
        server.runCommand("gamerule spawn_mobs false");
        context.waitTicks(40);
    }

    private static List<String> mobsIn(ServerWorld world) {
        List<String> ids = new java.util.ArrayList<>();
        for (MobEntity mob : world.getEntitiesByType(net.minecraft.util.TypeFilter.instanceOf(MobEntity.class), mob -> true)) {
            ids.add(Registries.ENTITY_TYPE.getId(mob.getType()).toString());
        }
        return ids;
    }

    // ------------------------------------------------------------------ rendering

    private static void showMobs(ClientGameTestContext context, TestServerContext server) {
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = srv.getOverworld();
            BlockPos stage = PortalBuilder.safeSpot(world, 4000, 4000, -60);
            player.teleport(world, stage.getX() + 0.5, stage.getY(), stage.getZ() + 0.5, Set.of(), 0.0F, 8.0F, false);
            List<String> mobs = Manifest.mobs();
            int perRow = 6;
            for (int i = 0; i < mobs.size(); i++) {
                EntityType<?> type = ModEntities.type(mobs.get(i));
                Entity entity = type.create(world, SpawnReason.COMMAND);
                check(entity != null, "can create " + mobs.get(i));
                double x = stage.getX() + 0.5 + (i % perRow - (perRow - 1) / 2.0) * 3.2;
                double z = stage.getZ() + 0.5 + 8 + (i / perRow) * 5.5;
                entity.refreshPositionAndAngles(x, stage.getY(), z, 180.0F, 0.0F);
                if (entity instanceof MobEntity mob) {
                    mob.setAiDisabled(true);
                    mob.setPersistent();
                }
                world.spawnEntity(entity);
            }
        });
        context.waitTicks(100);
        context.takeScreenshot("mobs");
    }

    private static void showBlocks(ClientGameTestContext context, TestServerContext server) {
        server.runOnServer(srv -> {
            ServerPlayerEntity player = player(srv);
            ServerWorld world = srv.getOverworld();
            BlockPos stage = PortalBuilder.safeSpot(world, 6000, 6000, -60);
            int perRow = 14;
            int i = 0;
            for (var entry : ModBlocks.all().entrySet()) {
                if (entry.getKey().endsWith("_stairs") || entry.getKey().endsWith("_slab")) {
                    continue;
                }
                BlockPos at = new BlockPos(stage.getX() + (i % perRow) * 2 - perRow, stage.getY() + 12 - (i / perRow) * 2, stage.getZ() + 24);
                world.setBlockState(at, entry.getValue().getDefaultState());
                if (at.getY() > stage.getY()) {
                    world.setBlockState(at.down(), Blocks.AIR.getDefaultState());
                }
                i++;
            }
            player.teleport(world, stage.getX() + 0.5, stage.getY() + 6, stage.getZ() + 0.5, Set.of(), 0.0F, 12.0F, false);
            player.changeGameMode(GameMode.SPECTATOR);
        });
        context.waitTicks(100);
        context.takeScreenshot("blocks");
    }

    // ------------------------------------------------------------------ helpers

    private static RegistryKey<World> realmKey(String id) {
        return RegistryKey.of(RegistryKeys.WORLD, Identifier.of("multiverse", id));
    }

    private static ServerPlayerEntity player(MinecraftServer server) {
        return server.getPlayerManager().getPlayerList().get(0);
    }

    private static float wrapDegrees(float degrees) {
        float d = degrees % 360.0F;
        if (d >= 180.0F) {
            d -= 360.0F;
        }
        if (d < -180.0F) {
            d += 360.0F;
        }
        return d;
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError("Multiverse check failed: " + message);
        }
        System.out.println("[multiverse-gametest] ok: " + message);
    }
}
