package fr.couchcraft.motion;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.geckolib3.geo.render.built.GeoBone;
import java.util.Arrays;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;

final class SwingProbe {
    static void run(boolean real) {
        assert real == Swing.hasClip();
        for (var main : HumanoidArm.values()) for (var hand : InteractionHand.values()) {
            boolean right = (main == HumanoidArm.RIGHT) != (hand == InteractionHand.OFF_HAND);
            int active = right ? 3 : 2;
            int other = right ? 2 : 3;
            MotionProbe v = new MotionProbe(1);
            v.p.swinging = true;
            v.p.unsupported = true; // pas de signal de marche SPA pour cette vue
            v.p.main = main;
            v.p.hand = hand;
            v.p.primary.empty = v.p.other.empty = false;
            for (float speed : new float[]{0, .8f}) {
                v.event.speed = speed;
                // Minage continu sans relâcher le bouton. La progression se répète.
                for (int strike = 0; strike < 2; strike++) {
                    float high = -1;
                    for (float progress : new float[]{0, .08f, .25f, .42f, .75f}) {
                        v.p.progress = progress;
                        v.render();
                        v.check(other, -.3f);
                        v.check(other + 4, -.3f);
                        v.check(8, -.3f);
                        high = Math.max(high, v.bones[active].x);
                        v.motion.end();
                        v.unchanged();
                    }
                    assert high > .75f;
                }
            }
            v.p.progress = .25f;
            v.render();
            float forward = v.bones[active].x;
            v.motion.end();
            v.p.pitch = 70;
            v.render();
            assert v.bones[active].x < forward;
            v.motion.end();
            v.p.use = true;
            v.p.used = hand;
            v.skip();
            v.p.use = false;
            v.cap.retained = false;
            v.skip();

            var player = new LocalPlayer();
            player.main = main;
            player.hand = hand;
            player.swinging = true;
            player.progress = .25f;
            var cap = new PlayerCapability(player);
            cap.initModelWithTexture("test", "");
            // Ordre et noms du modèle des bras séparés de Silver Bell.
            for (String name : new String[]{"LeftArm", "LeftForeArm", "LeftHandLocator",
                                           "RightArm", "RightForeArm", "RightHandLocator"})
                cap.model.getGeoModel().bones.add(new GeoBone(name));
            for (var side : HumanoidArm.values()) {
                float[] base = new float[72], copy = base.clone();
                HandPass.apply(copy, cap.model, player, cap, side, .5f);
                boolean hit = right == (side == HumanoidArm.RIGHT);
                int upper = right ? 36 : 0;
                for (int i = 0; i < copy.length; i++)
                    assert (copy[i] != base[i]) == (hit && (i == upper || i == upper + 12));
                cap.disabled = true;
                copy = base.clone();
                HandPass.apply(copy, cap.model, player, cap, side, .5f);
                assert Arrays.equals(copy, base);
                cap.disabled = false;
            }
        }
        // Un squelette sans jambes ne doit pas perdre les mouvements des bras.
        MotionProbe compact = new MotionProbe(0);
        compact.cap.model.map.remove("LeftLeg".hashCode());
        compact.p.swinging = true;
        compact.p.progress = .25f;
        compact.render();
        assert compact.bones[3].x > -.3f && compact.bones[3].x < .1f;
        compact.motion.end();
        compact.unchanged();

        if (!real) {
            MotionProbe held = new MotionProbe(0);
            held.p.primary.empty = false;
            held.render();
            held.check(3, -.3f);
            held.check(7, -.3f);
            held.check(2, held.p.angle + .02f);
            held.motion.end();
            held.unchanged();
        }
        System.out.println("OK — minage continu à l’arrêt et en marche, deux mains et deux vues.");
    }
}
