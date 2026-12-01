package dev.fxderico.multiverse.world;

import dev.fxderico.multiverse.portal.PortalBuilder;
import dev.fxderico.multiverse.portal.TravelMemory;
import dev.fxderico.multiverse.realm.Realm;
import java.util.List;
import java.util.Set;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;

/** There is no void in the Aether: fall off an island and you are caught and sent back where you came from. */
public final class AetherVoid {
    private static final int GRACE = 24;

    private AetherVoid() {
    }

    public static void register() {
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            if (server.getTicks() % 4 != 0) {
                return;
            }
            Realm aether = Realm.byId("aether").orElse(null);
            if (aether == null) {
                return;
            }
            ServerWorld world = server.getWorld(aether.worldKey());
            if (world == null) {
                return;
            }
            for (ServerPlayerEntity player : List.copyOf(world.getPlayers())) {
                if (player.getY() < world.getBottomY() - GRACE && !player.isSpectator()) {
                    rescue(player, aether);
                }
            }
        });
    }

    private static void rescue(ServerPlayerEntity player, Realm aether) {
        TravelMemory.Plan plan = TravelMemory.plan(player, aether.worldKey(), aether);
        ServerWorld destination = player.getEntityWorld().getServer().getWorld(plan.destination());
        if (destination == null) {
            destination = player.getEntityWorld().getServer().getOverworld();
        }
        int x = player.getBlockX();
        int z = player.getBlockZ();
        double y;
        if (destination.getDimension().hasCeiling()) {
            BlockPos spot = PortalBuilder.safeSpot(destination, x, z, destination.getSeaLevel() + 8);
            y = spot.getY();
        } else {
            y = Math.min(destination.getTopYInclusive(), destination.getBottomY() + destination.getLogicalHeight() - 1) - 6;
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOW_FALLING, 20 * 45, 0));
        }
        TravelMemory.set(player, plan.stack());
        player.fallDistance = 0;
        player.teleport(destination, x + 0.5, y, z + 0.5, Set.of(), player.getYaw(), player.getPitch(), true);
        player.setVelocity(0, 0, 0);
    }
}
