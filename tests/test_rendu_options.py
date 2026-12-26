"""Contrats des trois fichiers de rendu du profil, sans réseau."""

import unittest

from rendu_options import SHADER_FILE, options


class RenduOptions(unittest.TestCase):
    def config(self, **overrides):
        return dict({"engine": "omega", "shader": "unbound", "quality": "high",
                     "distance": "default", "backend": "default"}, **overrides)

    def test_inactive_preserves_preferences(self):
        old = "SHADER_STYLE=4\r\nCUSTOM=1\r\n"
        self.assertEqual(options(self.config(engine="classic", shader="off"), old), ({}, {}, old))
        self.assertEqual(options(self.config(shader="off"), old), ({}, {"enableShaders": "false"}, old))

    def test_minecraft_graphics_api_is_json_and_view_only(self):
        for backend in ("opengl", "vulkan"):
            for distance in ("8", "12", "16", "24", "32"):
                mc, _, _ = options(self.config(backend=backend, distance=distance))
                self.assertEqual(mc, {"preferredGraphicsBackend": f'"{backend}"', "renderDistance": distance})
        mc, _, _ = options(self.config(engine="classic", shader="off", distance="16"))
        self.assertEqual(mc, {"renderDistance": "16"})

    def test_both_styles_all_four_profiles_use_one_pack(self):
        self.assertEqual(SHADER_FILE, "ComplementaryUnbound_r5.10.1.zip")
        # Six réglages discriminants parmi les quatorze options pilotées par le pack.
        keys = ("SHADOW_QUALITY", "shadowDistance", "FXAA_DEFINE", "ENTITY_SHADOW",
                "COLORED_LIGHTING", "WORLD_SPACE_REFLECTIONS")
        presets = {
            "low":    ["0", "96.0", "-1", "-1", "0", "-1"],
            "medium": ["2", "128.0", "1", "-1", "0", "-1"],
            "high":   ["2", "192.0", "1", "1", "0", "-1"],
            "ultra":  ["2", "224.0", "1", "1", "256", "1"],
        }
        for quality, expected in presets.items():
            previous = ""
            for style, number in (("unbound", "4"), ("reimagined", "1")):
                with self.subTest(quality=quality, style=style):
                    selection = self.config(quality=quality, shader=style)
                    mc, iris, previous = options(selection, previous)
                    self.assertFalse(mc)
                    self.assertEqual(iris, {"enableShaders": "true", "shaderPack": SHADER_FILE})
                    lines = previous.splitlines()
                    self.assertEqual(len(lines), 15)
                    fields = dict(line.split("=", 1) for line in lines)
                    self.assertEqual(fields["SHADER_STYLE"], number)
                    self.assertEqual([fields[k] for k in keys], expected)
                    self.assertEqual(options(selection, previous)[2], previous)

    def test_keeps_independent_custom_preferences_and_drops_old_duplicates(self):
        old = ("# Réglages manuels\r\n! Détails\r\n  SHADER_STYLE:1\r\nSHADER_STYLE=1\r\n"
               "SHADOW_QUALITY 3\nshadowDistance=32.0\nMY_OPTION=2\nMY_TEXT=ab\\\n"
               "SHADOW_QUALITY=texte\nCLOUD_QUALITY=\\\n    0\nEXTRA=4\n")
        _, _, result = options(self.config(), old)
        self.assertIn("# Réglages manuels\n! Détails\nMY_OPTION=2\nMY_TEXT=ab\\\nSHADOW_QUALITY=texte\nEXTRA=4\n", result)
        self.assertIn("shadowDistance=192.0\n", result)
        self.assertNotIn("    0\n", result)
        self.assertEqual(result.count("SHADER_STYLE"), 1)
        self.assertEqual(options(self.config(), result)[2], result)
        self.assertTrue(options(self.config(), "CUSTOM=abc\\")[2].startswith("CUSTOM=abc\\\n\nSHADER_STYLE=4\n"))

    def test_incompatible_or_unknown_values_are_rejected(self):
        for fields in ({"backend": "metal"}, {"engine": "classic"}, {"fps_limit": "260"},
                       {"fps_limit": "60\nenableVsync:false"}, {"fps_limit": 30},
                       {"engine": "classic", "shader": "off", "backend": "vulkan"},
                       {"distance": "16\nfullscreen:false"}, {"quality": "bad"}, {"shader": "bad"}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                options(self.config(**fields))
