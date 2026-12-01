package dev.fxderico.multiverse.portal;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.block.RealmPortalBlock;
import dev.fxderico.multiverse.realm.Realm;
import dev.fxderico.multiverse.registry.ModPortals;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import net.minecraft.block.BlockState;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityDimensions;
import net.minecraft.network.packet.s2c.play.PositionFlag;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.state.property.Properties;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.BlockLocating;
import net.minecraft.world.TeleportTarget;
import net.minecraft.world.border.WorldBorder;
import net.minecraft.world.dimension.DimensionType;
import net.minecraft.world.dimension.NetherPortal;
import net.minecraft.world.poi.PointOfInterest;
import net.minecraft.world.poi.PointOfInterestStorage;
import org.jspecify.annotations.Nullable;

/**
 * Turns "an entity stood in a realm portal" into a teleport target. The destination is always
 * reached through a portal of the same realm, found with the portal point of interest storage or
 * generated if none is within range, so travel works in both directions and never piles up
 * duplicate portals.
 */
public final class PortalTravel {
    /** Same search radius vanilla uses when travelling into the overworld. */
    private static final int SEARCH_RADIUS = 128;

    private PortalTravel() {
    }

    @Nullable
    public static TeleportTarget createTarget(ServerWorld from, Entity entity, BlockPos portalPos) {
        BlockState sourceState = from.getBlockState(portalPos);
        Optional<Realm> maybeRealm = Realm.byPortalState(sourceState);
        if (maybeRealm.isEmpty()) {
            return null;
        }
        Realm realm = maybeRealm.get();
        TravelMemory.Plan plan = TravelMemory.plan(entity, from.getRegistryKey(), realm);
        ServerWorld planned = from.getServer().getWorld(plan.destination());
        if (planned == null) {
            Multiverse.LOGGER.warn("Destination {} is not loaded, sending {} to the overworld", plan.destination().getValue(), entity.getName().getString());
        }
        final ServerWorld destination = planned != null ? planned : from.getServer().getOverworld();
        if (destination == from) {
            return null;
        }
        WorldBorder border = destination.getWorldBorder();
        double scale = DimensionType.getCoordinateScaleFactor(from.getDimension(), destination.getDimension());
        BlockPos scaled = border.clampFloored(entity.getX() * scale, entity.getY(), entity.getZ() * scale);
        Direction.Axis sourceAxis = sourceState.get(RealmPortalBlock.AXIS);

        List<Identifier> newStack = plan.stack();
        Optional<BlockPos> existing = findExisting(destination, realm, scaled, border);
        BlockLocating.Rectangle exit;
        TeleportTarget.PostDimensionTransition transition;
        if (existing.isPresent()) {
            BlockPos found = existing.get();
            BlockState foundState = destination.getBlockState(found);
            exit = BlockLocating.getLargestRectangle(found, foundState.get(Properties.HORIZONTAL_AXIS), 21, Direction.Axis.Y, 21,
                    pos -> destination.getBlockState(pos) == foundState);
            transition = TeleportTarget.SEND_TRAVEL_THROUGH_PORTAL_PACKET.then(e -> e.addPortalChunkTicketAt(found));
        } else {
            PortalFrame built = PortalBuilder.create(destination, realm, scaled, sourceAxis);
            if (!built.isValid()) {
                Multiverse.LOGGER.error("Could not create a {} portal near {}", realm.id(), scaled);
                return null;
            }
            exit = new BlockLocating.Rectangle(built.lowerLeft(), built.width(), built.height());
            transition = TeleportTarget.SEND_TRAVEL_THROUGH_PORTAL_PACKET.then(TeleportTarget.ADD_PORTAL_CHUNK_TICKET);
        }
        transition = transition.then(e -> TravelMemory.set(e, newStack));
        return exitTarget(entity, portalPos, sourceState, exit, destination, transition);
    }

    private static Optional<BlockPos> findExisting(ServerWorld world, Realm realm, BlockPos around, WorldBorder border) {
        PointOfInterestStorage storage = world.getPointOfInterestStorage();
        storage.preloadChunks(world, around, SEARCH_RADIUS);
        return storage.getInSquare(type -> type.matchesKey(ModPortals.POI_KEY), around, SEARCH_RADIUS, PointOfInterestStorage.OccupationStatus.ANY)
                .map(PointOfInterest::getPos)
                .filter(border::contains)
                .filter(pos -> world.getBlockState(pos).isOf(realm.portalBlock()))
                .min(Comparator.<BlockPos>comparingDouble(pos -> pos.getSquaredDistance(around)).thenComparingInt(BlockPos::getY));
    }

    /** Places the entity inside the exit portal at the same relative spot and with the same facing, like vanilla. */
    private static TeleportTarget exitTarget(Entity entity, BlockPos sourcePos, BlockState sourceState, BlockLocating.Rectangle exit,
                                             ServerWorld world, TeleportTarget.PostDimensionTransition transition) {
        Direction.Axis sourceAxis = sourceState.get(Properties.HORIZONTAL_AXIS);
        BlockLocating.Rectangle sourceRect = BlockLocating.getLargestRectangle(sourcePos, sourceAxis, 21, Direction.Axis.Y, 21,
                pos -> entity.getEntityWorld().getBlockState(pos) == sourceState);
        Vec3d inPortal = entity.positionInPortal(sourceAxis, sourceRect);

        BlockPos lower = exit.lowerLeft;
        BlockState exitState = world.getBlockState(lower);
        Direction.Axis exitAxis = exitState.getOrEmpty(Properties.HORIZONTAL_AXIS).orElse(Direction.Axis.X);
        EntityDimensions dims = entity.getDimensions(entity.getPose());
        int yaw = sourceAxis == exitAxis ? 0 : 90;
        double along = dims.width() / 2.0 + (exit.width - dims.width()) * inPortal.getX();
        double up = (exit.height - dims.height()) * inPortal.getY();
        double normal = 0.5 + inPortal.getZ();
        boolean x = exitAxis == Direction.Axis.X;
        Vec3d spot = new Vec3d(lower.getX() + (x ? along : normal), lower.getY() + up, lower.getZ() + (x ? normal : along));
        Vec3d open = NetherPortal.findOpenPosition(spot, world, entity, dims);
        return new TeleportTarget(world, open, Vec3d.ZERO, yaw, 0.0F, PositionFlag.combine(PositionFlag.DELTA, PositionFlag.ROT), transition);
    }
}
