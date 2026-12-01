package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.EscapeDangerGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.sound.SoundEvent;
import net.minecraft.world.World;

/** Shared behaviour of the shy, harmless ground animals: wander, watch the player and run when hurt. */
public abstract class RealmCritter extends PathAwareEntity {
    private final SoundEvent ambient;
    private final SoundEvent hurt;
    private final SoundEvent death;
    private final double fleeSpeed;

    protected RealmCritter(EntityType<? extends RealmCritter> type, World world, SoundEvent ambient, SoundEvent hurt,
                           SoundEvent death, double fleeSpeed) {
        super(type, world);
        this.ambient = ambient;
        this.hurt = hurt;
        this.death = death;
        this.fleeSpeed = fleeSpeed;
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(1, new EscapeDangerGoal(this, fleeSpeed));
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.9));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8.0F));
        goalSelector.add(7, new LookAroundGoal(this));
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
