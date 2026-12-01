package dev.fxderico.multiverse.command;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import dev.fxderico.multiverse.portal.PortalBuilder;
import dev.fxderico.multiverse.portal.PortalFrame;
import dev.fxderico.multiverse.portal.TravelMemory;
import dev.fxderico.multiverse.realm.Realm;
import java.util.Optional;
import java.util.Set;
import java.util.stream.Collectors;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.command.argument.BlockPosArgumentType;
import net.minecraft.command.argument.EntityArgumentType;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;

/** /multiverse list | where | tp | portal, mostly for testing and for creative building. */
public final class MultiverseCommand {
    private static final SuggestionProvider<ServerCommandSource> REALMS = (ctx, builder) -> {
        Realm.all().forEach(r -> builder.suggest(r.id()));
        return builder.buildFuture();
    };

    private MultiverseCommand() {
    }

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registry, environment) -> build(dispatcher));
    }

    private static void build(CommandDispatcher<ServerCommandSource> dispatcher) {
        dispatcher.register(CommandManager.literal("multiverse")
                .then(CommandManager.literal("list").executes(ctx -> {
                    String names = Realm.all().stream().map(Realm::id).collect(Collectors.joining(", "));
                    ctx.getSource().sendFeedback(() -> msg("multiverse.command.realm_list", "Realms: %s", names), false);
                    return Realm.all().size();
                }))
                .then(CommandManager.literal("where").executes(ctx -> where(ctx.getSource())))
                .then(CommandManager.literal("tp")
                        .requires(CommandManager.requirePermissionLevel(CommandManager.GAMEMASTERS_CHECK))
                        .then(CommandManager.argument("realm", StringArgumentType.word()).suggests(REALMS)
                                .executes(ctx -> teleport(ctx, ctx.getSource().getPlayerOrThrow()))
                                .then(CommandManager.argument("player", EntityArgumentType.player())
                                        .executes(ctx -> teleport(ctx, EntityArgumentType.getPlayer(ctx, "player"))))))
                .then(CommandManager.literal("portal")
                        .requires(CommandManager.requirePermissionLevel(CommandManager.GAMEMASTERS_CHECK))
                        .then(CommandManager.argument("realm", StringArgumentType.word()).suggests(REALMS)
                                .executes(ctx -> portal(ctx, BlockPos.ofFloored(ctx.getSource().getPosition())))
                                .then(CommandManager.argument("pos", BlockPosArgumentType.blockPos())
                                        .executes(ctx -> portal(ctx, BlockPosArgumentType.getBlockPos(ctx, "pos")))))));
    }

    /** Translated on clients that have the mod, readable in the server console through the fallback. */
    private static Text msg(String key, String fallback, Object... args) {
        return Text.translatableWithFallback(key, fallback, args);
    }

    private static Realm realm(CommandContext<ServerCommandSource> ctx) throws CommandSyntaxException {
        String id = StringArgumentType.getString(ctx, "realm");
        Optional<Realm> realm = Realm.byId(id);
        if (realm.isEmpty()) {
            throw new com.mojang.brigadier.exceptions.SimpleCommandExceptionType(msg("multiverse.command.unknown_realm", "Unknown realm: %s", id)).create();
        }
        return realm.get();
    }

    private static int where(ServerCommandSource source) throws CommandSyntaxException {
        ServerPlayerEntity player = source.getPlayerOrThrow();
        String here = player.getEntityWorld().getRegistryKey().getValue().toString();
        String stack = TravelMemory.stackOf(player).isEmpty() ? "none"
                : TravelMemory.stackOf(player).stream().map(Object::toString).collect(Collectors.joining(" > "));
        source.sendFeedback(() -> msg("multiverse.command.where", "You are in %s. Previous dimensions: %s.", here, stack), false);
        return 1;
    }

    private static int teleport(CommandContext<ServerCommandSource> ctx, ServerPlayerEntity player) throws CommandSyntaxException {
        Realm realm = realm(ctx);
        ServerWorld destination = ctx.getSource().getServer().getWorld(realm.worldKey());
        if (destination == null) {
            throw new com.mojang.brigadier.exceptions.SimpleCommandExceptionType(msg("multiverse.command.unknown_realm", "Unknown realm: %s", realm.id())).create();
        }
        TravelMemory.Plan plan = TravelMemory.plan(player, player.getEntityWorld().getRegistryKey(), realm);
        BlockPos spot = PortalBuilder.safeSpot(destination, player.getBlockX(), player.getBlockZ(), player.getBlockY());
        TravelMemory.set(player, plan.stack());
        player.teleport(destination, spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, Set.of(), player.getYaw(), player.getPitch(), true);
        ctx.getSource().sendFeedback(() -> msg("multiverse.command.travelled", "Travelled to %s.", realm.displayName()), true);
        return 1;
    }

    private static int portal(CommandContext<ServerCommandSource> ctx, BlockPos pos) throws CommandSyntaxException {
        Realm realm = realm(ctx);
        ServerWorld world = ctx.getSource().getWorld();
        PortalFrame frame = PortalBuilder.create(world, realm, pos, Direction.Axis.X);
        ctx.getSource().sendFeedback(() -> msg("multiverse.command.portal_built", "Built a %s portal at %s.", realm.displayName(),
                frame.lowerLeft().toShortString()), true);
        return 1;
    }
}
