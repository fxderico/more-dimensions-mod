package dev.fxderico.multiverse.client;

import dev.fxderico.multiverse.Multiverse;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.client.render.entity.state.LivingEntityRenderState;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.util.Identifier;

public class RealmMobRenderer extends MobEntityRenderer<MobEntity, LivingEntityRenderState, RealmEntityModel> {
    private final Identifier texture;

    public RealmMobRenderer(EntityRendererFactory.Context context, EntityModelLayer layer, String id, float shadow) {
        super(context, new RealmEntityModel(context.getPart(layer), MobModelSpec.load(id)), shadow);
        this.texture = Multiverse.id("textures/entity/" + id + ".png");
    }

    @Override
    public Identifier getTexture(LivingEntityRenderState state) {
        return texture;
    }

    @Override
    public LivingEntityRenderState createRenderState() {
        return new LivingEntityRenderState();
    }
}
