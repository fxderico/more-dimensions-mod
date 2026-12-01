package dev.fxderico.multiverse.mixin;

import dev.fxderico.multiverse.block.RealmPortalBlock;
import net.minecraft.block.BlockState;
import net.minecraft.fluid.FlowableFluid;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Vanilla keeps water and lava out of its own portals by name. Realm portals have no collision, so
 * without this a flow of fluid would wash a portal away, which really happens in the wet caves of
 * the Sculk Abyss.
 */
@Mixin(FlowableFluid.class)
public abstract class FlowableFluidMixin {
    @Inject(method = "canFill(Lnet/minecraft/block/BlockState;)Z", at = @At("HEAD"), cancellable = true)
    private static void multiverse$portalsStayDry(BlockState state, CallbackInfoReturnable<Boolean> cir) {
        if (state.getBlock() instanceof RealmPortalBlock) {
            cir.setReturnValue(false);
        }
    }
}
