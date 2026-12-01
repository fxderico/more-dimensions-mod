package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;

/** A shy deer of the fungal forests whose antlers glow in the dark. */
public class GlowStagEntity extends RealmCritter {
    public GlowStagEntity(EntityType<? extends GlowStagEntity> type, World world) {
        super(type, world, SoundEvents.ENTITY_GOAT_AMBIENT, SoundEvents.ENTITY_GOAT_HURT, SoundEvents.ENTITY_GOAT_DEATH, 1.5);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.MAX_HEALTH, 18.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.27);
    }
}
