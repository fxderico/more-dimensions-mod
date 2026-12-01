package dev.fxderico.multiverse.entity;

import java.util.function.Consumer;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.world.World;

/**
 * Shared behaviour of the melee mobs: swim, wander, chase players and hit them with an on hit effect.
 * Subclasses set their sounds and say what a hit does.
 */
public abstract class RealmBrute extends HostileEntity {
    private final SoundEvent ambient;
    private final SoundEvent hurt;
    private final SoundEvent death;
    private final double chaseSpeed;
    private final boolean aggressive;
    private final Consumer<LivingEntity> onHit;

    protected RealmBrute(EntityType<? extends HostileEntity> type, World world, SoundEvent ambient, SoundEvent hurt, SoundEvent death,
                         double chaseSpeed, boolean aggressive, Consumer<LivingEntity> onHit) {
        super(type, world);
        this.ambient = ambient;
        this.hurt = hurt;
        this.death = death;
        this.chaseSpeed = chaseSpeed;
        this.aggressive = aggressive;
        this.onHit = onHit;
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(2, new MeleeAttackGoal(this, chaseSpeed, false));
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.9));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8.0F));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this));
        if (aggressive) {
            targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
        }
    }

    @Override
    public boolean tryAttack(ServerWorld world, Entity target) {
        boolean hit = super.tryAttack(world, target);
        if (hit && target instanceof LivingEntity living) {
            onHit.accept(living);
        }
        return hit;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ambient;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return hurt;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return death;
    }
}
