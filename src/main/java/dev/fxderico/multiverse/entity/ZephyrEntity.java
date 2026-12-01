package dev.fxderico.multiverse.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.projectile.WindChargeEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/** A drifting storm cloud that hovers around its target and throws gusts of wind. */
public class ZephyrEntity extends FloatingShooterEntity {
    public ZephyrEntity(EntityType<? extends ZephyrEntity> type, World world) {
        super(type, world);
        this.experiencePoints = 8;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return createFloaterAttributes().add(EntityAttributes.MAX_HEALTH, 18.0);
    }

    @Override
    protected void shoot(ServerWorld world, Vec3d from, Vec3d dir) {
        WindChargeEntity gust = new WindChargeEntity(world, from.x + dir.x, from.y + dir.y, from.z + dir.z, dir.multiply(0.9));
        gust.setOwner(this);
        world.spawnEntity(gust);
        playSound(SoundEvents.ENTITY_BREEZE_SHOOT, 1.0F, 1.0F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SoundEvents.ENTITY_BREEZE_IDLE_AIR;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_BREEZE_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_BREEZE_DEATH;
    }
}
