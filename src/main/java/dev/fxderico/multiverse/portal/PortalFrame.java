package dev.fxderico.multiverse.portal;

import dev.fxderico.multiverse.block.RealmPortalBlock;
import dev.fxderico.multiverse.realm.Realm;
import java.util.Optional;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.BlockView;
import net.minecraft.world.WorldAccess;

/**
 * A rectangular frame of a realm's frame blocks. The interior is at least 2x3 and at most 21x21,
 * the same limits as a nether portal.
 */
public final class PortalFrame {
    public static final int MIN_WIDTH = 2;
    public static final int MAX_WIDTH = 21;
    public static final int MIN_HEIGHT = 3;
    public static final int MAX_HEIGHT = 21;

    private static final PortalFrame INVALID = new PortalFrame(Direction.Axis.X, BlockPos.ORIGIN, 0, 0, 0);

    private final Direction.Axis axis;
    private final BlockPos lowerLeft;
    private final int width;
    private final int height;
    private final int portalBlocks;

    private PortalFrame(Direction.Axis axis, BlockPos lowerLeft, int width, int height, int portalBlocks) {
        this.axis = axis;
        this.lowerLeft = lowerLeft;
        this.width = width;
        this.height = height;
        this.portalBlocks = portalBlocks;
    }

    /** Looks for a frame that has not been lit yet around {@code pos}, trying both horizontal axes. */
    public static Optional<PortalFrame> findNew(BlockView world, BlockPos pos, Realm realm) {
        for (Direction.Axis axis : new Direction.Axis[]{Direction.Axis.X, Direction.Axis.Z}) {
            PortalFrame frame = detect(world, pos, axis, realm);
            if (frame.isValid() && frame.portalBlocks == 0) {
                return Optional.of(frame);
            }
        }
        return Optional.empty();
    }

    public static PortalFrame detect(BlockView world, BlockPos start, Direction.Axis axis, Realm realm) {
        Direction positive = axis == Direction.Axis.X ? Direction.EAST : Direction.SOUTH;
        Direction negative = positive.getOpposite();
        if (!inside(world.getBlockState(start), realm)) {
            return INVALID;
        }
        BlockPos p = start;
        for (int i = 0; i < MAX_HEIGHT && p.getY() > world.getBottomY() && inside(world.getBlockState(p.down()), realm); i++) {
            p = p.down();
        }
        for (int i = 0; i < MAX_WIDTH && inside(world.getBlockState(p.offset(negative)), realm); i++) {
            p = p.offset(negative);
        }
        int w = 0;
        while (w <= MAX_WIDTH) {
            BlockPos q = p.offset(positive, w);
            if (!inside(world.getBlockState(q), realm)) {
                break;
            }
            if (!realm.isFrame(world.getBlockState(q.down()))) {
                return INVALID;
            }
            w++;
        }
        if (w < MIN_WIDTH || w > MAX_WIDTH) {
            return INVALID;
        }
        if (!realm.isFrame(world.getBlockState(p.offset(negative))) || !realm.isFrame(world.getBlockState(p.offset(positive, w)))) {
            return INVALID;
        }
        int h = 0;
        int portals = 0;
        outer:
        for (; h < MAX_HEIGHT; h++) {
            BlockPos row = p.up(h);
            if (!realm.isFrame(world.getBlockState(row.offset(negative))) || !realm.isFrame(world.getBlockState(row.offset(positive, w)))) {
                break;
            }
            for (int i = 0; i < w; i++) {
                BlockState s = world.getBlockState(row.offset(positive, i));
                if (!inside(s, realm)) {
                    break outer;
                }
                if (s.isOf(realm.portalBlock())) {
                    portals++;
                }
            }
        }
        if (h < MIN_HEIGHT || h > MAX_HEIGHT) {
            return INVALID;
        }
        for (int i = 0; i < w; i++) {
            if (!realm.isFrame(world.getBlockState(p.up(h).offset(positive, i)))) {
                return INVALID;
            }
        }
        return new PortalFrame(axis, p, w, h, portals);
    }

    private static boolean inside(BlockState state, Realm realm) {
        return state.isAir() || state.isIn(BlockTags.FIRE) || state.isOf(realm.portalBlock());
    }

    public boolean isValid() {
        return width >= MIN_WIDTH && width <= MAX_WIDTH && height >= MIN_HEIGHT && height <= MAX_HEIGHT;
    }

    /** True when the frame is intact and every interior block is already a portal. */
    public boolean wasAlreadyValid() {
        return isValid() && portalBlocks == width * height;
    }

    public void fill(WorldAccess world, Realm realm) {
        BlockState state = realm.portalBlock().getDefaultState().with(RealmPortalBlock.AXIS, axis);
        Direction positive = axis == Direction.Axis.X ? Direction.EAST : Direction.SOUTH;
        for (int i = 0; i < width; i++) {
            for (int j = 0; j < height; j++) {
                world.setBlockState(lowerLeft.offset(positive, i).up(j), state, Block.NOTIFY_LISTENERS | Block.FORCE_STATE);
            }
        }
    }

    public Direction.Axis axis() {
        return axis;
    }

    public BlockPos lowerLeft() {
        return lowerLeft;
    }

    public int width() {
        return width;
    }

    public int height() {
        return height;
    }
}
