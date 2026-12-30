package fr.couchcraft.models.mixin;

import com.elfmcys.yesstevemodel.client.renderer.layer.CustomPlayerItemInHandLayer;
import com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel;
import com.mojang.blaze3d.vertex.PoseStack;
import fr.couchcraft.models.BodyPass;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = CustomPlayerItemInHandLayer.class, remap = false)
abstract class HeldItems {
    @Inject(method = "renderItem(Lcom/elfmcys/yesstevemodel/geckolib3/geo/animated/AnimatedGeoModel;" +
            "Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/item/ItemStack;" +
            "Lnet/minecraft/world/item/ItemDisplayContext;Lnet/minecraft/world/entity/HumanoidArm;" +
            "Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;IF)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void couchcraft$item(AnimatedGeoModel model, LivingEntity player, ItemStack item,
            ItemDisplayContext display, HumanoidArm arm, PoseStack stack, SubmitNodeCollector output,
            int light, float tick, CallbackInfo result) {
        if (BodyPass.hideItem(player, arm)) result.cancel();
    }
}
