package dev.fxderico.multiverse.mixin;

import dev.fxderico.multiverse.world.BeaconEffects;
import java.util.List;
import java.util.Set;
import net.minecraft.block.entity.BeaconBlockEntity;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.world.World;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(BeaconBlockEntity.class)
public abstract class BeaconBlockEntityMixin {
    @Shadow
    @Final
    @Mutable
    public static List<List<RegistryEntry<StatusEffect>>> EFFECTS_BY_LEVEL;

    @Shadow
    @Final
    @Mutable
    private static Set<RegistryEntry<StatusEffect>> EFFECTS;

    @Inject(method = "<clinit>", at = @At("TAIL"))
    private static void multiverse$extendPowers(CallbackInfo ci) {
        EFFECTS_BY_LEVEL = BeaconEffects.byLevel();
        EFFECTS = BeaconEffects.all();
    }

    @Inject(method = "updateLevel", at = @At("RETURN"), cancellable = true)
    private static void multiverse$cheaperPyramid(World world, int x, int y, int z, CallbackInfoReturnable<Integer> cir) {
        cir.setReturnValue(BeaconEffects.cheaperLevel(cir.getReturnValueI()));
    }
}
