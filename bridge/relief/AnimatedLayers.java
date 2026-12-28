package fr.couchcraft.relief.mixin;

import com.huaxiaosheng.spapacks.client.RigPlayerModel;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.tr7zw.skinlayers.accessor.ModelPartInjector;
import dev.tr7zw.skinlayers.api.Mesh;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** SPA 2.1.0 dessine la tenue en un seul passage et saute le rendu des ModelPart enfants. */
@Mixin(value = RigPlayerModel.class, remap = false)
abstract class AnimatedLayers {
    @Shadow @Final private ModelPart[] parts;
    @Shadow @Final private ModelPart[] layers;
    @Unique private boolean couchcraft$skipRelief;

    // Au deuxième appel, SPA a déjà appliqué les masques de visibilité du corps et des vêtements.
    // Il rétablit ensuite les six drapeaux, y compris ceux qu'on masque ici pour éviter un doublon.
    @Inject(method = "drawRig(Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/blaze3d/vertex/VertexConsumer;III)Z",
            at = @At(value = "INVOKE", ordinal = 1, target =
                    "Lcom/huaxiaosheng/spapacks/client/AlexRenderer;draw(Lcom/huaxiaosheng/spapacks/rig/SkinnedMesh;" +
                    "Lcom/huaxiaosheng/spapacks/rig/RigSurface;[Lnet/minecraft/client/model/geom/ModelPart;" +
                    "Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/blaze3d/vertex/VertexConsumer;III)V"),
            remap = false)
    private void couchcraft$drawLayers(PoseStack pose, VertexConsumer output, int light, int overlay, int color,
                                       CallbackInfoReturnable<Boolean> callback) {
        if (couchcraft$skipRelief) return;
        PoseStack rest = null;
        try {
            for (int i = 0; i < layers.length; i++) {
                var layer = layers[i];
                if (!layer.visible || !((Object) layer instanceof ModelPartInjector injected)) continue;
                var mesh = injected.getInjectedMesh();
                var offset = injected.getOffsetProvider();
                if (mesh == null || mesh == Mesh.EMPTY || offset == null) continue;

                // Origine de la partie au repos, en blocs. SPA applique ensuite la déformation
                // des articulations et la pose de la vue courante à chaque sommet du relief.
                if (rest == null) rest = new PoseStack();
                else rest.setIdentity();
                var origin = parts[i].getInitialPose();
                rest.translate(origin.x() / 16F, origin.y() / 16F, origin.z() / 16F);
                injected.prepareTranslateAndRotate(rest);
                offset.applyOffset(rest, mesh);
                var bent = BendAccess.callSkinnedAtRest(output, pose.last(), i);
                mesh.render(layer, rest, bent, light, overlay, color);
                layer.visible = false;
            }
        } catch (RuntimeException | LinkageError error) {
            couchcraft$skipRelief = true;
            System.err.println("Couchcraft Relief · flat layer fallback (" + error.getClass().getSimpleName() + ")");
        }
    }
}
