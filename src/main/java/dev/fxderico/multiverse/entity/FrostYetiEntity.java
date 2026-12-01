package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;

public class FrostYetiEntity extends RealmBrute {
    public FrostYetiEntity(EntityType<? extends FrostYetiEntity> type, World world) {
        super(type, world, SoundEvents.ENTITY_POLAR_BEAR_AMBIENT, SoundEvents.ENTITY_POLAR_BEAR_HURT, SoundEvents.ENTITY_POLAR_BEAR_DEATH, 1.1, true, target -> {
            target.setFrozenTicks(target.getFrozenTicks() + 160);
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 1));
        });
        this.experiencePoints = 16;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 60.0)
                .add(EntityAttributes.ATTACK_DAMAGE, 9.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.27)
                .add(EntityAttributes.FOLLOW_RANGE, 24)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.5);
    }
}
