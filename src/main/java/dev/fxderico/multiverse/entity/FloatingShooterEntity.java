package dev.fxderico.multiverse.entity;

import java.util.EnumSet;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.control.FlightMoveControl;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.pathing.BirdNavigation;
import net.minecraft.entity.ai.pathing.EntityNavigation;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/** Shared flight, hovering and shooting behaviour of the floating casters. */
public abstract class FloatingShooterEntity extends HostileEntity {
    protected FloatingShooterEntity(EntityType<? extends FloatingShooterEntity> type, World world) {
        super(type, world);
        this.moveControl = new FlightMoveControl(this, 20, true);
        this.experiencePoints = 8;
        setNoGravity(true);
    }

    protected static DefaultAttributeContainer.Builder createFloaterAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 18.0)
                .add(EntityAttributes.FLYING_SPEED, 0.5)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.3)
                .add(EntityAttributes.FOLLOW_RANGE, 32.0)
                .add(EntityAttributes.ATTACK_DAMAGE, 2.0);
    }

    @Override
    protected EntityNavigation createNavigation(World world) {
        BirdNavigation nav = new BirdNavigation(this, world);
        nav.setCanSwim(false);
        return nav;
    }

    @Override
    protected void initGoals() {
        goalSelector.add(2, new ShootGoal(this));
        goalSelector.add(3, new HoverGoal(this));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 16.0F));
        targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public boolean handleFallDamage(double fallDistance, float damagePerDistance, DamageSource source) {
        return false;
    }

    @Override
    protected void fall(double heightDifference, boolean onGround, net.minecraft.block.BlockState state, net.minecraft.util.math.BlockPos landedPosition) {
    }

    /** Fires one projectile from {@code from} along {@code dir}. */
    protected abstract void shoot(ServerWorld world, Vec3d from, Vec3d dir);

    private static final class HoverGoal extends Goal {
        private final FloatingShooterEntity zephyr;
        private int cooldown;
        private int idleTicks;
        private Vec3d destination;

        HoverGoal(FloatingShooterEntity zephyr) {
            this.zephyr = zephyr;
            setControls(EnumSet.of(Control.MOVE));
        }

        @Override
        public boolean canStart() {
            return zephyr.getTarget() != null || zephyr.getRandom().nextInt(40) == 0;
        }

        @Override
        public void start() {
            cooldown = 0;
            destination = null;
            idleTicks = 80 + zephyr.getRandom().nextInt(80);
        }

        /** Without a target the default would re-roll the 1 in 40 chance every tick and the mob would hardly ever drift. */
        @Override
        public boolean shouldContinue() {
            return zephyr.getTarget() != null || --idleTicks > 0;
        }

        /** A flight move control only moves for one tick per call, so the destination has to be re-sent every tick. */
        @Override
        public void tick() {
            if (--cooldown <= 0 || destination == null) {
                cooldown = 20 + zephyr.getRandom().nextInt(20);
                LivingEntity target = zephyr.getTarget();
                Vec3d anchor = target != null ? target.getEntityPos().add(0, 4, 0) : zephyr.getEntityPos();
                double angle = zephyr.getRandom().nextDouble() * Math.PI * 2;
                double radius = target != null ? 7 + zephyr.getRandom().nextInt(5) : 6;
                destination = new Vec3d(anchor.x + Math.cos(angle) * radius, anchor.y + zephyr.getRandom().nextInt(4) - (target == null ? 1 : 0),
                        anchor.z + Math.sin(angle) * radius);
            }
            zephyr.getMoveControl().moveTo(destination.x, destination.y, destination.z, 1.0);
        }
    }

    private static final class ShootGoal extends Goal {
        private final FloatingShooterEntity zephyr;
        private int charge;

        ShootGoal(FloatingShooterEntity zephyr) {
            this.zephyr = zephyr;
            setControls(EnumSet.of(Control.LOOK));
        }

        @Override
        public boolean canStart() {
            LivingEntity target = zephyr.getTarget();
            return target != null && target.isAlive() && zephyr.canSee(target);
        }

        @Override
        public void start() {
            charge = 0;
        }

        @Override
        public void tick() {
            LivingEntity target = zephyr.getTarget();
            if (target == null || !(zephyr.getEntityWorld() instanceof ServerWorld world)) {
                return;
            }
            zephyr.getLookControl().lookAt(target, 30.0F, 30.0F);
            if (zephyr.squaredDistanceTo(target) > 28 * 28) {
                return;
            }
            if (++charge >= 50) {
                charge = 0;
                Vec3d from = zephyr.getEyePos();
                Vec3d dir = target.getEyePos().subtract(from).normalize();
                zephyr.shoot(world, from, dir);
            }
        }
    }
}
