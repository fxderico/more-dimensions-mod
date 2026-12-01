package dev.fxderico.multiverse.entity;

import java.util.EnumSet;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/** A bouncy jelly that gets around purely by hopping, in long arcs toward its target. */
public class JellyHopperEntity extends HostileEntity {
    public JellyHopperEntity(EntityType<? extends JellyHopperEntity> type, World world) {
        super(type, world);
        this.experiencePoints = 5;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 16.0)
                .add(EntityAttributes.ATTACK_DAMAGE, 3.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.3)
                .add(EntityAttributes.FOLLOW_RANGE, 20.0);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(2, new HopGoal(this));
        targetSelector.add(1, new RevengeGoal(this));
        targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public boolean handleFallDamage(double fallDistance, float damagePerDistance, DamageSource source) {
        return false;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_SLIME_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_SLIME_DEATH;
    }

    private static final class HopGoal extends Goal {
        private final JellyHopperEntity jelly;
        private int cooldown = 20;
        private int attackCooldown;

        HopGoal(JellyHopperEntity jelly) {
            this.jelly = jelly;
            setControls(EnumSet.of(Control.JUMP, Control.MOVE, Control.LOOK));
        }

        @Override
        public boolean canStart() {
            return true;
        }

        @Override
        public void tick() {
            if (attackCooldown > 0) {
                attackCooldown--;
            }
            LivingEntity target = jelly.getTarget();
            if (target != null && jelly.getEntityWorld() instanceof ServerWorld world
                    && attackCooldown == 0 && jelly.getBoundingBox().expand(0.4).intersects(target.getBoundingBox())) {
                jelly.tryAttack(world, target);
                attackCooldown = 20;
            }
            if (--cooldown > 0 || !jelly.isOnGround()) {
                return;
            }
            cooldown = target != null ? 14 + jelly.getRandom().nextInt(8) : 30 + jelly.getRandom().nextInt(50);
            Vec3d dir;
            if (target != null) {
                dir = target.getEntityPos().subtract(jelly.getEntityPos());
                jelly.getLookControl().lookAt(target, 60.0F, 60.0F);
            } else if (jelly.getRandom().nextInt(3) == 0) {
                double a = jelly.getRandom().nextDouble() * Math.PI * 2;
                dir = new Vec3d(Math.cos(a), 0, Math.sin(a));
            } else {
                return;
            }
            Vec3d flat = new Vec3d(dir.x, 0, dir.z).normalize();
            double reach = target != null ? Math.min(0.55, 0.2 + dir.horizontalLength() * 0.05) : 0.3;
            jelly.setVelocity(flat.x * reach, 0.5, flat.z * reach);
            jelly.setYaw((float) (Math.toDegrees(Math.atan2(-flat.x, flat.z))));
            jelly.velocityDirty = true;
            jelly.playSound(SoundEvents.ENTITY_SLIME_JUMP, 0.8F, 1.0F + jelly.getRandom().nextFloat() * 0.3F);
        }
    }
}
