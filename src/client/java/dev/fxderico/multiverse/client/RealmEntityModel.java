package dev.fxderico.multiverse.client;

import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.client.render.entity.state.LivingEntityRenderState;

/** A mob model built from a {@link MobModelSpec}, animated by the part roles the spec declares. */
public class RealmEntityModel extends EntityModel<LivingEntityRenderState> {
    private static final float RAD = (float) (Math.PI / 180.0);

    private final MobModelSpec spec;
    private final Map<String, ModelPart> parts = new HashMap<>();

    public RealmEntityModel(ModelPart root, MobModelSpec spec) {
        super(root);
        this.spec = spec;
        for (MobModelSpec.Part p : spec.parts) {
            ModelPart parent = p.parent() == null ? root : parts.get(p.parent());
            parts.put(p.name(), parent.getChild(p.name()));
        }
    }

    public static TexturedModelData createData(MobModelSpec spec) {
        ModelData data = new ModelData();
        Map<String, ModelPartData> built = new HashMap<>();
        Map<String, float[]> pivots = new HashMap<>();
        for (MobModelSpec.Part p : spec.parts) {
            ModelPartData parent = p.parent() == null ? data.getRoot() : built.get(p.parent());
            float[] parentPivot = p.parent() == null ? new float[]{0, 0, 0} : pivots.get(p.parent());
            float[] box = p.box();
            ModelPartBuilder builder = ModelPartBuilder.create().uv(p.uv()[0], p.uv()[1]).mirrored(p.mirror())
                    .cuboid(box[0], box[1], box[2], box[3], box[4], box[5]);
            ModelTransform transform = ModelTransform.of(p.pivot()[0] - parentPivot[0], p.pivot()[1] - parentPivot[1],
                    p.pivot()[2] - parentPivot[2], p.rot()[0] * RAD, p.rot()[1] * RAD, p.rot()[2] * RAD);
            built.put(p.name(), parent.addChild(p.name(), builder, transform));
            pivots.put(p.name(), p.pivot());
        }
        return TexturedModelData.of(data, spec.textureWidth, spec.textureHeight);
    }

    @Override
    public void setAngles(LivingEntityRenderState state) {
        super.setAngles(state);
        float progress = state.limbSwingAnimationProgress;
        float amplitude = state.limbSwingAmplitude;
        float age = state.age;
        for (MobModelSpec.Part p : spec.parts) {
            ModelPart part = parts.get(p.name());
            for (MobModelSpec.Anim a : p.anims()) {
                switch (a.type()) {
                    case "look" -> {
                        part.yaw += state.relativeHeadYaw * RAD;
                        part.pitch += state.pitch * RAD;
                    }
                    case "swing" -> part.pitch += (float) Math.cos(progress * 0.6662F + a.phase() * Math.PI) * 1.4F * amplitude * a.amp();
                    case "flap" -> part.roll += a.sign() * (a.base() + a.amp() * (float) Math.sin(age * a.speed()));
                    case "sway" -> {
                        float delta = (float) Math.sin(age * a.speed() * 3.0F + a.phase()) * a.amp();
                        switch (a.axis()) {
                            case "y" -> part.yaw += delta;
                            case "z" -> part.roll += delta;
                            default -> part.pitch += delta;
                        }
                    }
                    case "bob" -> part.originY += (float) Math.sin(age * a.speed()) * a.amp();
                    default -> {
                    }
                }
            }
        }
    }
}
