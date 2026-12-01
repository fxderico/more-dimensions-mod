package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;

public class SculkStalkerEntity extends RealmBrute {
    public SculkStalkerEntity(EntityType<? extends SculkStalkerEntity> type, World world) {
        super(type, world, SoundEvents.ENTITY_WARDEN_AMBIENT, SoundEvents.ENTITY_WARDEN_HURT, SoundEvents.ENTITY_WARDEN_DEATH, 1.1, true, target -> {
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 200, 0));
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 60, 0));
        });
        this.experiencePoints = 14;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 40.0)
                .add(EntityAttributes.ATTACK_DAMAGE, 7.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.28)
                .add(EntityAttributes.FOLLOW_RANGE, 32)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.3);
    }
}
