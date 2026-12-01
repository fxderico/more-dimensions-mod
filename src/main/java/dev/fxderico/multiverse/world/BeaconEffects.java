package dev.fxderico.multiverse.world;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.registry.entry.RegistryEntry;

/**
 * The extended beacon power list. A mixin swaps this in for the vanilla list while BeaconBlockEntity
 * loads, so the screen, the packets and the power application all agree on the same effects.
 */
public final class BeaconEffects {
    private BeaconEffects() {
    }

    /** Tiers 1 to 3 are the primary powers, the last entry is the secondary power list. */
    public static List<List<RegistryEntry<StatusEffect>>> byLevel() {
        return List.of(
                List.of(StatusEffects.SPEED, StatusEffects.HASTE, StatusEffects.NIGHT_VISION, StatusEffects.WATER_BREATHING),
                List.of(StatusEffects.RESISTANCE, StatusEffects.JUMP_BOOST, StatusEffects.FIRE_RESISTANCE, StatusEffects.SLOW_FALLING),
                List.of(StatusEffects.STRENGTH, StatusEffects.LUCK, StatusEffects.DOLPHINS_GRACE),
                List.of(StatusEffects.REGENERATION, StatusEffects.ABSORPTION, StatusEffects.HEALTH_BOOST, StatusEffects.CONDUIT_POWER));
    }

    public static Set<RegistryEntry<StatusEffect>> all() {
        Set<RegistryEntry<StatusEffect>> all = new HashSet<>();
        byLevel().forEach(all::addAll);
        return all;
    }

    /** One pyramid layer fewer than vanilla: a 3x3 base now reaches level 2, a 7x7 base reaches the maximum. */
    public static int cheaperLevel(int vanillaLevel) {
        return vanillaLevel <= 0 ? 0 : Math.min(4, vanillaLevel + 1);
    }

    public static void register() {
        // The mixin does the work; nothing to do at runtime.
    }
}
