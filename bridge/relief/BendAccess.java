package fr.couchcraft.relief.mixin;

import com.huaxiaosheng.spapacks.client.RigBend;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(value = RigBend.class, remap = false)
public interface BendAccess {
    @Invoker(value = "skinnedAtRest", remap = false)
    static VertexConsumer callSkinnedAtRest(VertexConsumer output, PoseStack.Pose pose, int slot) {
        throw new AssertionError("Couchcraft Relief: RigBend accessor missing");
    }
}
