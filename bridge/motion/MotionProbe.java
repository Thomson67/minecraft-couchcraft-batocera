package fr.couchcraft.motion;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.renderer.ModelPreviewRenderer;
import com.elfmcys.yesstevemodel.geckolib3.core.event.predicate.AnimationEvent;
import com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone;
import net.minecraft.client.player.AbstractClientPlayer;
import org.joml.Vector3f;

final class MotionProbe {
    static final class Bone implements IBone {
        final Vector3f rest = new Vector3f();
        float y, x = -0.3f, ry=.1f, rz=-.04f;
        boolean fail;
        Bone(float y) { this.y = y; rest.x = 0.02f; }
        public float getPivotY() { return y; }
        public float getRotationY(){return ry;}
        public void setRotationY(float f){ry=f;}
        public float getRotationZ(){return rz;}
        public void setRotationZ(float f){rz=f;}
        public float getRotationX() { return x; }
        public void setRotationX(float f) {
            if (fail) { fail = false; throw new IllegalStateException(); }
            x = f;
        }
        public Vector3f getInitialRotation() { return rest; }
    }

    static final String[] NAMES = {"LeftLeg", "RightLeg", "LeftArm", "RightArm",
                                  "LeftLowerLeg", "RightLowerLeg", "LeftForeArm", "RightForeArm", "Head"};
    final AbstractClientPlayer p = new AbstractClientPlayer();
    final AnimationEvent<?> event = new AnimationEvent<>();
    final PlayerCapability cap = new PlayerCapability(p);
    final Motion motion = new Motion(cap);
    final Bone[] bones = new Bone[9];

    MotionProbe(int i) {
        p.uuid = new java.util.UUID(0, i % 4);
        p.angle = 0.22f + i / 30f;
        cap.initModelWithTexture("model", "");
        for (int n = 0; n < bones.length; n++) {
            bones[n] = new Bone(n == 2 || n == 3 ? 20 : 10);
            cap.model.map.put(NAMES[n].hashCode(), bones[n]);
        }
    }

    void check(int n, float expected) {
        assert Math.abs(bones[n].x - expected) < 1e-5 : n + " -> " + bones[n].x + " vs " + expected;
    }

    void render() {
        motion.begin();
        Motion.apply(cap, event);
    }

    void unchanged() {
        for (int n = 0; n < bones.length; n++) {
            check(n, -0.3f);
            assert bones[n].ry == .1f && bones[n].rz == -.04f;
        }
    }

    void skip() {
        render();
        unchanged();
        motion.end();
    }

    void run() {
        render();
        Motion.apply(cap, event);
        check(0, p.angle + .02f);
        check(1, -p.angle + .02f);
        check(2, p.angle + .02f);
        check(3, -p.angle + .02f);
        for (int n = 4; n < 8; n++) check(n, .19f);
        check(8, -.3f);
        motion.end();
        unchanged();
    }

    public static void main(String[] args) {
        SwingProbe.run(false);
        // Quatre identités locales dans quatre niveaux. Les secondes passes
        // au même instant ne doivent ni échantillonner ni additionner deux fois.
        MotionProbe[] views = new MotionProbe[16];
        for (int i = 0; i < views.length; i++) views[i] = new MotionProbe(i);
        for (int i = 15; i >= 0; i--) {
            MotionProbe v = views[i];
            v.run();
            v.run();
            assert v.p.calls == 1;
            v.p.tickCount++;
            v.run();
            assert v.p.calls == 2;
        }
        MotionProbe a = views[0], b = views[4];
        a.render();
        b.run();
        a.check(0, a.p.angle + .02f);
        a.motion.end();
        a.unchanged();
        Motion.apply(a.cap, a.event);
        a.unchanged();

        MotionProbe v = new MotionProbe(1);
        v.cap.retained = false; v.skip(); v.cap.retained = true;
        v.cap.disabled = true; v.skip(); v.cap.disabled = false;
        v.cap.state = false; v.skip(); v.cap.state = true;
        v.cap.switching = true; v.skip(); v.cap.switching = false;
        ModelPreviewRenderer.preview = true; v.skip(); ModelPreviewRenderer.preview = false;
        ModelPreviewRenderer.extra = true; v.skip(); ModelPreviewRenderer.extra = false;
        v.p.offGround = true; v.skip(); v.p.offGround = false;
        v.p.passenger = true; v.skip(); v.p.passenger = false;
        v.p.crouch = true; v.skip(); v.p.crouch = false;
        v.p.swim = true; v.skip(); v.p.swim = false;
        v.p.water = true; v.skip(); v.p.water = false;
        v.p.flight = true; v.skip(); v.p.flight = false;
        v.p.climb = true; v.skip(); v.p.climb = false;
        v.p.use = true; v.skip(); v.p.use = false;
        v.p.swinging = true; v.skip(); v.p.swinging = false;
        v.p.hurtTime = 3; v.skip(); v.p.hurtTime = 0;
        v.p.unsupported = true; v.skip(); v.p.unsupported = false;
        v.event.speed = 0; v.skip();
        assert v.p.calls == 0;
        v.event.speed = .235f; v.render(); v.check(0, (-.3f + .02f + v.p.angle) / 2);
        v.motion.end(); v.unchanged();

        for (String missing : new String[]{"Head", "LeftLeg", "RightArm"}) {
            v = new MotionProbe(1); v.cap.model.map.remove(missing.hashCode()); v.skip();
            assert v.p.calls == 0;
        }
        v = new MotionProbe(0); v.bones[2].y = 7; v.skip();
        v = new MotionProbe(1); v.cap.model.map.remove("LeftLowerLeg".hashCode());
        v.render(); v.check(0, v.p.angle + .02f + .085f); v.check(1, -v.p.angle + .02f + .085f);
        v.check(4, -.3f); v.check(5, -.3f); v.motion.end(); v.unchanged();
        v = new MotionProbe(1); v.p.angle = Float.NaN; v.skip();
        v = new MotionProbe(2); v.bones[3].fail = true; v.skip(); v.skip();
        assert v.p.calls == 1;
        b.run();
        System.out.println("OK — quatre joueurs × quatre vues simulées, actions, morphologies et restauration.");
    }
}
