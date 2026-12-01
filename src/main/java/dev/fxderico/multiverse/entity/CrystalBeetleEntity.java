package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;

public class CrystalBeetleEntity extends RealmBrute {
    public CrystalBeetleEntity(EntityType<? extends CrystalBeetleEntity> type, World world) {
        super(type, world, SoundEvents.ENTITY_SILVERFISH_AMBIENT, SoundEvents.BLOCK_AMETHYST_BLOCK_HIT, SoundEvents.BLOCK_AMETHYST_CLUSTER_BREAK, 1.1, false, target -> {
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.GLOWING, 160, 0));
            target.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 100, 0));
        });
        this.experiencePoints = 6;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 20.0)
                .add(EntityAttributes.ATTACK_DAMAGE, 4.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.24)
                .add(EntityAttributes.FOLLOW_RANGE, 16)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.2)
                .add(EntityAttributes.ARMOR, 10.0);
    }
}
