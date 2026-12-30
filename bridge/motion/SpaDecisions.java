package fr.couchcraft.motion.mixin;

import com.huaxiaosheng.spapacks.client.PlayerAnimations;
import net.minecraft.client.player.AbstractClientPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(value = PlayerAnimations.class, remap = false)
public interface SpaDecisions {
    // Quand BPM remplace le rendu vanilla, RigPlayerModel.pose n'est pas appelé.
    @Invoker(value = "decide", remap = false)
    static void couchcraft$decide(AbstractClientPlayer player, double seconds, float yaw, float pitch) {
        throw new AssertionError("Mixin SPA absent");
    }
}
