package dev.fxderico.multiverse.portal;

import dev.fxderico.multiverse.Multiverse;
import dev.fxderico.multiverse.realm.Realm;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.entity.Entity;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.util.Identifier;
import net.minecraft.world.World;

/**
 * Remembers where an entity came from, as a stack of dimensions. Going into a realm pushes the
 * dimension you left, using the realm's own portal from inside pops it again. The stack is saved
 * with the entity, so it works per player on a server and survives restarts.
 */
public final class TravelMemory {
    private static final int MAX_DEPTH = 8;

    public static final AttachmentType<List<Identifier>> STACK = AttachmentRegistry.createPersistent(
            Multiverse.id("travel_stack"), Identifier.CODEC.listOf());

    public record Plan(RegistryKey<World> destination, List<Identifier> stack) {
    }

    private TravelMemory() {
    }

    public static void register() {
        // Referencing STACK registers the attachment; this method exists so init order is explicit.
    }

    public static List<Identifier> stackOf(Entity entity) {
        return List.copyOf(entity.getAttachedOrElse(STACK, List.of()));
    }

    public static void set(Entity entity, List<Identifier> stack) {
        if (stack.isEmpty()) {
            entity.removeAttached(STACK);
        } else {
            entity.setAttached(STACK, List.copyOf(stack));
        }
    }

    /**
     * Works out where a portal of {@code portal} sends an entity standing in {@code current}.
     */
    public static Plan plan(Entity entity, RegistryKey<World> current, Realm portal) {
        List<Identifier> stack = new ArrayList<>(entity.getAttachedOrElse(STACK, List.of()));
        if (current.equals(portal.worldKey())) {
            RegistryKey<World> destination = World.OVERWORLD;
            if (!stack.isEmpty()) {
                destination = RegistryKey.of(RegistryKeys.WORLD, stack.remove(stack.size() - 1));
            }
            return new Plan(destination, stack);
        }
        int existing = stack.indexOf(portal.worldKey().getValue());
        if (existing >= 0) {
            stack = new ArrayList<>(stack.subList(0, existing));
        } else {
            stack.add(current.getValue());
            while (stack.size() > MAX_DEPTH) {
                stack.remove(0);
            }
        }
        return new Plan(portal.worldKey(), stack);
    }
}
