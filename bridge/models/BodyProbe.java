package fr.couchcraft.models;

import com.elfmcys.yesstevemodel.client.renderer.ModelPreviewRenderer;
import com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone;
import dev.tr7zw.firstperson.access.LivingEntityRenderStateAccess;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

final class BodyProbe {
    static final class State extends AvatarRenderState implements LivingEntityRenderStateAccess {
        boolean camera, left, right;
        public boolean isCameraEntity(){return camera;}
        public boolean hideLeftArm(){return left;}
        public boolean hideRightArm(){return right;}
    }
    static final class Bone implements IBone {
        float x = 1.25f, y = 0.75f, z = -0.5f;
        public float getScaleX(){return x;}
        public float getScaleY(){return y;}
        public float getScaleZ(){return z;}
        public void setScaleX(float scale){x = scale;}
        public void setScaleY(float scale){y = scale;}
        public void setScaleZ(float scale){z = scale;}
        void check(boolean masked) {
            assert masked ? (x == 0 && y == 0 && z == 0) : (x == 1.25f && y == 0.75f && z == -0.5f);
        }
    }

    static void run(Player[][] copies) throws Exception {
        var compat = Class.forName("fr.couchcraft.models.mixin.FirstPerson").getDeclaredMethod(
                "couchcraft$firstPerson", CallbackInfoReturnable.class);
        compat.setAccessible(true);
        var mc = Minecraft.getInstance();
        String mask = System.getenv("COUCHCRAFT_BODY_MASK");
        for (int i = 0; i < 4; i++) {
            mc.player = (LocalPlayer) copies[i][i];
            for (int j = 0; j < 4; j++) {
                var cap = Models.lookup(copies[i][j]).orElseThrow();
                var other = Models.lookup(copies[i][(j + 1) % 4]).orElseThrow();
                var head = new Bone();
                var hat = new Bone();
                var left = new Bone();
                var right = new Bone();
                var map = cap.model.map;
                map.put((i < 2 ? "AllHead" : "Head").hashCode(), head);
                map.put("Hat".hashCode(), hat);
                map.put("LeftArm".hashCode(), left);
                map.put("RightArm".hashCode(), right);
                for (int mode = 0; mode < 4; mode++) for (int hands = 0; hands < 4; hands++) {
                    var view = new State();
                    view.camera = mode != 1; // F5 ou capture ordinaire
                    view.left = (hands & 1) != 0;
                    view.right = (hands & 2) != 0;
                    ModelPreviewRenderer.preview = mode == 2;
                    ModelPreviewRenderer.extra = mode == 3;
                    boolean body = i == j && mask.charAt(i) == '1' && mode == 0;
                    BodyPass.begin(cap, view);
                    try {
                        var result = new CallbackInfoReturnable<Boolean>();
                        compat.invoke(null, result);
                        assert body ? result.value == Boolean.TRUE : result.value == null;
                        BodyPass.mask(other);
                        head.check(false);
                        BodyPass.mask(cap);
                        BodyPass.mask(cap); // Une seconde passe ne remplace pas l'échelle d'origine.
                        head.check(body);
                        hat.check(body);
                        left.check(body && view.left);
                        right.check(body && view.right);
                        assert BodyPass.hideItem(copies[i][j], HumanoidArm.LEFT) == (body && view.left);
                        assert BodyPass.hideItem(copies[i][j], HumanoidArm.RIGHT) == (body && view.right);
                        assert !BodyPass.hideItem(copies[i][(j + 1) % 4], HumanoidArm.LEFT);
                        BodyPass.begin(other, new State());
                        assert !BodyPass.active();
                        BodyPass.end(other);
                        assert BodyPass.active() == body;
                    } finally {
                        BodyPass.end(cap);
                    }
                    assert !BodyPass.active();
                    for (var bone : new Bone[]{head, hat, left, right}) bone.check(false);
                }
            }
        }
        ModelPreviewRenderer.extra = ModelPreviewRenderer.preview = false;
        System.out.println("OK — corps " + mask + ", 16 avatars, bras, objets, F5, aperçu, miniature et restauration.");
    }
}
