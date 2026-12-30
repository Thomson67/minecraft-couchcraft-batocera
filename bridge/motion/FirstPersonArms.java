package fr.couchcraft.motion.mixin;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.entity.PlayerGeoEntity;
import com.elfmcys.yesstevemodel.client.model.ModelAssembly;
import com.elfmcys.yesstevemodel.client.renderer.HandItemRenderer;
import com.mojang.blaze3d.vertex.PoseStack;
import fr.couchcraft.motion.HandPass;
import java.util.Arrays;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.world.entity.HumanoidArm;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(value = HandItemRenderer.class, remap = false)
abstract class FirstPersonArms {
    @Shadow(remap = false) private PlayerGeoEntity geoModel;

    // Le second copyOf contient les pivots. Seule la copie des transformations
    // de la main demandée peut être modifiée, jamais le modèle partagé.
    @Redirect(method = "renderHandItem(Lnet/minecraft/client/player/LocalPlayer;" +
            "Lcom/elfmcys/yesstevemodel/client/model/ModelAssembly;" +
            "Lcom/elfmcys/yesstevemodel/capability/PlayerCapability;Lnet/minecraft/world/entity/HumanoidArm;" +
            "Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;IF)V",
            at = @At(value = "INVOKE", target = "Ljava/util/Arrays;copyOf([FI)[F", ordinal = 0), remap = false)
    private float[] couchcraft$hand(float[] source, int length, LocalPlayer player, ModelAssembly assembly,
            PlayerCapability cap, HumanoidArm side, PoseStack stack, SubmitNodeCollector output,
            int light, float tick) {
        float[] copy = Arrays.copyOf(source, length);
        if (geoModel != null) HandPass.apply(copy, geoModel.getCurrentModel(), player, cap, side, tick);
        return copy;
    }
}
