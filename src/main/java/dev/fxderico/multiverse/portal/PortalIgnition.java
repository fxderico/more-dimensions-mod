package dev.fxderico.multiverse.portal;

import dev.fxderico.multiverse.realm.Realm;
import java.util.Optional;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.block.BlockState;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraft.world.event.GameEvent;

/** Lights a frame with flint and steel (a fire charge works too). */
public final class PortalIgnition {
    private PortalIgnition() {
    }

    public static void register() {
        UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
            ItemStack stack = player.getStackInHand(hand);
            boolean flint = stack.isOf(Items.FLINT_AND_STEEL);
            boolean charge = stack.isOf(Items.FIRE_CHARGE);
            if ((!flint && !charge) || player.isSpectator()) {
                return ActionResult.PASS;
            }
            BlockState clicked = world.getBlockState(hit.getBlockPos());
            BlockPos start = hit.getBlockPos().offset(hit.getSide());
            for (Realm realm : Realm.all()) {
                if (!realm.isFrame(clicked)) {
                    continue;
                }
                Optional<PortalFrame> frame = PortalFrame.findNew(world, start, realm);
                if (frame.isEmpty()) {
                    continue;
                }
                if (!world.isClient()) {
                    frame.get().fill(world, realm);
                    SoundEvent sound = flint ? SoundEvents.ITEM_FLINTANDSTEEL_USE : SoundEvents.ITEM_FIRECHARGE_USE;
                    world.playSound(null, start, sound, SoundCategory.BLOCKS, 1.0F, world.getRandom().nextFloat() * 0.4F + 0.8F);
                    world.emitGameEvent(player, GameEvent.BLOCK_PLACE, start);
                    if (flint) {
                        stack.damage(1, player, hand);
                    } else {
                        stack.decrementUnlessCreative(1, player);
                    }
                }
                return ActionResult.SUCCESS;
            }
            return ActionResult.PASS;
        });
    }

    /** Lights the frame around {@code pos} without needing an item, used by the command. */
    public static boolean light(World world, BlockPos pos, Realm realm) {
        Optional<PortalFrame> frame = PortalFrame.findNew(world, pos, realm);
        frame.ifPresent(f -> f.fill(world, realm));
        return frame.isPresent();
    }
}
