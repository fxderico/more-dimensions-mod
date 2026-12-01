package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.projectile.SmallFireballEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/** A burning skull that drifts over the magma fields and spits fireballs. */
public class EmberWraithEntity extends FloatingShooterEntity {
    public EmberWraithEntity(EntityType<? extends EmberWraithEntity> type, World world) {
        super(type, world);
        this.experiencePoints = 10;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return createFloaterAttributes().add(EntityAttributes.MAX_HEALTH, 22.0);
    }

    @Override
    protected void shoot(ServerWorld world, Vec3d from, Vec3d dir) {
        SmallFireballEntity fireball = new SmallFireballEntity(world, this, dir.multiply(0.6));
        fireball.setPosition(from.x + dir.x, from.y + dir.y, from.z + dir.z);
        world.spawnEntity(fireball);
        playSound(SoundEvents.ENTITY_BLAZE_SHOOT, 1.0F, 1.0F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SoundEvents.ENTITY_BLAZE_AMBIENT;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_BLAZE_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_BLAZE_DEATH;
    }
}
