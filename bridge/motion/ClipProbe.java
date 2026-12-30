package fr.couchcraft.motion;

import com.huaxiaosheng.spapacks.animation.Clip;
import com.huaxiaosheng.spapacks.client.PlayerAnimations;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

final class ClipProbe {
    public static void main(String[] args) throws Exception {
        SwingProbe.run(true);
        for (String name : new String[]{"walking", "running", "walk_back", "walk_left", "walk_right"}) {
            String path = "/assets/spa_packs/spa/bent/" + name + ".json";
            try (var in = new InputStreamReader(Clip.class.getResourceAsStream(path), StandardCharsets.UTF_8)) {
                PlayerAnimations.clip = Clip.parse(name, in);
            }
            int steps = PlayerAnimations.clip.end() * 8;
            MotionProbe[] views = new MotionProbe[4];
            for (int i = 0; i < 4; i++) {
                MotionProbe v = views[i] = new MotionProbe(i);
                if (i >= 2) {
                    for (int n = 4; n < 8; n++) v.cap.model.map.remove(MotionProbe.NAMES[n].hashCode());
                }
            }
            for (int f = 0; f < steps; f++) {
                for (int i = 0; i < 4; i++) {
                    MotionProbe v = views[i];
                    PlayerAnimations.phase = (f + steps * i / 4) / 8.0;
                    v.p.tickCount++;
                    v.render();
                    for (int j = 0; j < (i < 2 ? 8 : 4); j++) {
                        float x = v.bones[j].x;
                        assert x != -.3f && Float.isFinite(x);
                        if (j == 4 || j == 5) assert x <= .021f;
                        if (j == 6 || j == 7) assert x >= .019f;
                    }
                    v.check(8, -.3f);
                }
                for (int i = 3; i >= 0; i--) {
                    views[i].motion.end();
                    views[i].unchanged();
                }
            }
            for (var v : views) assert steps > 0 && v.p.calls == steps;
            System.out.println("OK — " + name + " · " + steps + " poses × 4 vues simulées");
        }
    }
}
