package dev.fxderico.multiverse.portal;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.block.RealmPortalBlock;
import dev.fxderico.multiverse.realm.Realm;
import java.util.Optional;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.registry.Registries;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.MathHelper;
import net.minecraft.world.Heightmap;
import net.minecraft.world.border.WorldBorder;

/** Generates the arrival portal when a destination has none nearby. */
public final class PortalBuilder {
    private static final int SEARCH_RADIUS = 16;

    private PortalBuilder() {
    }

    /**
     * Builds a lit portal for {@code realm} near {@code target}. The returned frame has its lower
     * left interior corner at the spot where the portal was placed.
     */
    public static PortalFrame create(ServerWorld world, Realm realm, BlockPos target, Direction.Axis axis) {
        Direction along = axis == Direction.Axis.X ? Direction.EAST : Direction.SOUTH;
        Direction across = along.rotateYClockwise();
        BlockPos origin = findSite(world, target, along, across).orElseGet(() -> makePlatform(world, realm, target, along, across));
        // Plants, snow layers and the like have no collision but would sit inside the portal, so clear the whole box first.
        for (int a = -1; a <= 2; a++) {
            for (int n = -1; n <= 1; n++) {
                for (int y = 0; y <= 3; y++) {
                    BlockPos cell = origin.offset(along, a).offset(across, n).up(y);
                    if (!world.getBlockState(cell).isAir()) {
                        world.setBlockState(cell, Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);
                    }
                }
            }
        }
        BlockState frame = realm.defaultFrame().getDefaultState();
        for (int a = -1; a <= 2; a++) {
            for (int y = -1; y <= 3; y++) {
                boolean edge = a == -1 || a == 2 || y == -1 || y == 3;
                if (edge) {
                    world.setBlockState(origin.offset(along, a).up(y), frame, Block.NOTIFY_ALL);
                }
            }
        }
        PortalFrame built = PortalFrame.detect(world, origin, axis, realm);
        built.fill(world, realm);
        return built;
    }

    private static Optional<BlockPos> findSite(ServerWorld world, BlockPos target, Direction along, Direction across) {
        WorldBorder border = world.getWorldBorder();
        int bottom = world.getBottomY() + 3;
        int top = Math.min(world.getTopYInclusive(), world.getBottomY() + world.getLogicalHeight() - 1) - 6;
        boolean ceiling = world.getDimension().hasCeiling();
        BlockPos best = null;
        double bestScore = Double.MAX_VALUE;
        BlockPos.Mutable cursor = new BlockPos.Mutable();
        for (int dx = -SEARCH_RADIUS; dx <= SEARCH_RADIUS; dx++) {
            for (int dz = -SEARCH_RADIUS; dz <= SEARCH_RADIUS; dz++) {
                double horizontal = dx * dx + dz * dz;
                if (horizontal >= bestScore) {
                    continue;
                }
                int x = target.getX() + dx;
                int z = target.getZ() + dz;
                if (!border.contains(new BlockPos(x, target.getY(), z))) {
                    continue;
                }
                int start = ceiling ? top : Math.min(top, world.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, x, z) + 1);
                int bestY = Integer.MIN_VALUE;
                final int surface = start;
                for (int y = start; y >= bottom; y--) {
                    cursor.set(x, y, z);
                    if (!solidFloor(world, cursor.down()) || !clear(world, cursor)) {
                        continue;
                    }
                    if (!footprintFits(world, cursor, along, across)) {
                        continue;
                    }
                    if (!ceiling) {
                        bestY = y;
                        break;
                    }
                    if (bestY == Integer.MIN_VALUE || Math.abs(y - target.getY()) < Math.abs(bestY - target.getY())) {
                        bestY = y;
                    }
                }
                if (bestY != Integer.MIN_VALUE) {
                    // Caves have a ceiling, so stay near the requested height there. Elsewhere prefer the surface:
                    // a site ten blocks below it costs as much as being seven blocks further away.
                    double score = horizontal + (ceiling ? Math.pow(bestY - target.getY(), 2) * 0.05 : Math.pow(surface - bestY, 2) * 0.5);
                    if (score < bestScore) {
                        bestScore = score;
                        best = new BlockPos(x, bestY, z);
                    }
                }
            }
        }
        return Optional.ofNullable(best);
    }

    private static boolean footprintFits(ServerWorld world, BlockPos origin, Direction along, Direction across) {
        for (int a = -1; a <= 2; a++) {
            for (int n = -1; n <= 1; n++) {
                BlockPos column = origin.offset(along, a).offset(across, n);
                if (!solidFloor(world, column.down())) {
                    return false;
                }
                for (int y = 0; y <= 3; y++) {
                    BlockPos cell = column.up(y);
                    if (!clear(world, cell) || world.getBlockState(cell).getBlock() instanceof RealmPortalBlock) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    private static boolean solidFloor(ServerWorld world, BlockPos pos) {
        BlockState state = world.getBlockState(pos);
        return state.isSideSolidFullSquare(world, pos, Direction.UP) && state.getFluidState().isEmpty() && !state.isOf(Blocks.BEDROCK);
    }

    private static boolean clear(ServerWorld world, BlockPos pos) {
        BlockState state = world.getBlockState(pos);
        return state.getCollisionShape(world, pos).isEmpty() && state.getFluidState().isEmpty();
    }

    /** Last resort: a floating pad made of the realm's own stone with air carved above it. */
    private static BlockPos makePlatform(ServerWorld world, Realm realm, BlockPos target, Direction along, Direction across) {
        int bottom = world.getBottomY() + 6;
        int top = Math.min(world.getTopYInclusive(), world.getBottomY() + world.getLogicalHeight() - 1) - 10;
        int y = MathHelper.clamp(target.getY(), bottom, Math.max(bottom, top));
        BlockPos origin = new BlockPos(target.getX(), y, target.getZ());
        for (int attempt = 0; attempt < 8 && touchesPortal(world, origin, along, across); attempt++) {
            origin = origin.offset(across, 8);
        }
        Multiverse.LOGGER.info("No flat ground near {} in {}, building a platform for the {} portal", target.toShortString(),
                world.getRegistryKey().getValue(), realm.id());
        BlockState floor = Registries.BLOCK.get(realm.baseBlockId()).getDefaultState();
        for (int a = -2; a <= 3; a++) {
            for (int n = -2; n <= 2; n++) {
                BlockPos column = origin.offset(along, a).offset(across, n);
                world.setBlockState(column.down(), floor, Block.NOTIFY_ALL);
                for (int up = 0; up <= 4; up++) {
                    world.setBlockState(column.up(up), Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);
                }
            }
        }
        return origin;
    }

    /** Whether the area a platform would clear, with some margin, already holds part of a portal. */
    private static boolean touchesPortal(ServerWorld world, BlockPos origin, Direction along, Direction across) {
        for (int a = -4; a <= 5; a++) {
            for (int n = -4; n <= 4; n++) {
                for (int up = -2; up <= 6; up++) {
                    if (world.getBlockState(origin.offset(along, a).offset(across, n).up(up)).getBlock() instanceof RealmPortalBlock) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** A standing spot with two clear blocks above solid ground, used by the command and the void rescue. */
    public static BlockPos safeSpot(ServerWorld world, int x, int z, int preferredY) {
        int bottom = world.getBottomY() + 2;
        int top = Math.min(world.getTopYInclusive(), world.getBottomY() + world.getLogicalHeight() - 1) - 3;
        boolean ceiling = world.getDimension().hasCeiling();
        int start = ceiling ? top : Math.min(top, world.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, x, z));
        BlockPos.Mutable cursor = new BlockPos.Mutable();
        int found = Integer.MIN_VALUE;
        for (int y = start; y >= bottom; y--) {
            cursor.set(x, y, z);
            if (solidFloor(world, cursor.down()) && clear(world, cursor) && clear(world, cursor.up())) {
                if (!ceiling) {
                    return cursor.toImmutable();
                }
                if (found == Integer.MIN_VALUE || Math.abs(y - preferredY) < Math.abs(found - preferredY)) {
                    found = y;
                }
            }
        }
        if (found != Integer.MIN_VALUE) {
            return new BlockPos(x, found, z);
        }
        int y = MathHelper.clamp(preferredY, bottom + 4, Math.max(bottom + 4, top - 6));
        BlockPos spot = new BlockPos(x, y, z);
        BlockState floor = Registries.BLOCK.get(Realm.byWorld(world.getRegistryKey()).map(Realm::baseBlockId)
                .orElse(net.minecraft.util.Identifier.of("minecraft:stone"))).getDefaultState();
        for (int a = -1; a <= 1; a++) {
            for (int b = -1; b <= 1; b++) {
                world.setBlockState(spot.add(a, -1, b), floor, Block.NOTIFY_ALL);
                world.setBlockState(spot.add(a, 0, b), Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);
                world.setBlockState(spot.add(a, 1, b), Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);
            }
        }
        return spot;
    }
}
