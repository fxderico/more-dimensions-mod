package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;

public class HoneyGolemEntity extends RealmBrute {
    public HoneyGolemEntity(EntityType<? extends HoneyGolemEntity> type, World world) {
        super(type, world, SoundEvents.ENTITY_IRON_GOLEM_STEP, SoundEvents.ENTITY_IRON_GOLEM_HURT, SoundEvents.ENTITY_IRON_GOLEM_DEATH, 1.0, false, target -> {
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 100, 1));
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.MINING_FATIGUE, 100, 0));
        });
        this.experiencePoints = 12;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 70.0)
                .add(EntityAttributes.ATTACK_DAMAGE, 8.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.23)
                .add(EntityAttributes.FOLLOW_RANGE, 20)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.6);
    }
}
