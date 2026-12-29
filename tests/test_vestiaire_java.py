"""Tenues Microsoft locales, préparation réelle des profils, sans accès réseau."""
from dataclasses import replace
import json
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4

import comptes
import langues
import microsoft_auth as auth
import online
import test_comptes
import test_vestiaire
from test_catalogue import silent


class JavaSkins(unittest.TestCase):
    def setUp(self):
        fixture = test_vestiaire.Dressing()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.c, self.v, self.f = fixture.c, fixture.v, fixture.f
        self.user = replace(test_comptes.example(), name="Joueur1")
        root = self.c.base.ROOT
        (root / comptes.CONFIG).write_text(self.user.client_id)
        self.a = self.c._accounts = comptes.Accounts(root, root / "run")
        self.enterContext(patch.object(auth, "_request", side_effect=AssertionError))
        self.login(self.user)
        self.link = self.c.storage / "CustomSkinLoader/LocalSkin/skins"
        self.local = dict.fromkeys(self.v.players(), "mage")

    def login(self, account):
        with patch.object(auth, "login", return_value=account):
            self.a.login(None, threading.Event())

    def save(self, choice, enabled=True):
        values = dict(enabled=enabled, choices=self.local, java=dict(name=self.a.active_name(), choice=choice))
        self.v.save("classic", values, silent)

    def play(self, key="classic"):
        env = self.f.launch_env(key)
        rooms = online.Rooms(self.c, {"id": key}, langues.Text("fr"))
        with patch("lancement.direct_command", return_value=["java"]):
            game = rooms.prepare(env, {"role": "play"})
        self.addCleanup(game.close)
        return game

    def test_account_default_masks_only_homonym_and_restores_local_link(self):
        data = self.v.open("classic", silent)
        self.assertEqual(data["java"], dict(name="Joueur1", choice=None, custom=None, restored=None))
        self.assertEqual(data["names"], list(self.local))
        self.save(None)
        game = self.play()
        temporary = self.link.readlink()
        self.assertFalse((self.link / "Joueur1.png").exists())
        for guest in ("Player2", "Player3", "Player4"):
            self.assertEqual((self.link / (guest + ".png")).read_bytes(), self.f.mock_data["mage.png"])
        game.close()
        self.assertFalse(temporary.exists())
        self.assertEqual((self.link / "Joueur1.png").read_bytes(), self.f.mock_data["mage.png"])

    def test_same_name_different_accounts_local_mode_and_reset(self):
        self.save("panda")
        game = self.play()
        self.assertEqual((self.link / "Joueur1.png").read_bytes(), self.f.mock_data["panda.png"])
        self.assertEqual((self.link / "Player2.png").read_bytes(), self.f.mock_data["mage.png"])
        game.close()
        self.a.select(False)
        self.assertNotIn("java", self.v.open("classic", silent))
        self.v.save("classic", dict(enabled=True, choices=self.local), silent)
        self.login(replace(self.user, uuid=str(uuid4())))
        self.assertIsNone(self.v.open("classic", silent)["java"]["choice"])
        self.save("renard")
        self.login(self.user)
        self.assertEqual(self.v.open("classic", silent)["java"]["choice"], "panda")
        state = self.v.current("classic")
        for private in (self.user.uuid, self.user.token, self.user.refresh_token):
            self.assertNotIn(private, json.dumps(state))
        self.save(None)
        self.assertIsNone(self.v.open("classic", silent)["java"]["choice"])
        self.assertEqual(self.v.current("classic")["choices"], self.local)

    def test_campaign_uses_renewed_name_and_keeps_custom_after_removal(self):
        self.c.install("phare", silent)
        self.v.open("classic", silent)
        custom = self.c.storage / "skins/Joueur1.png"
        custom.write_bytes(test_vestiaire.skin("tenue"))
        self.assertEqual(self.v.open("classic", silent)["java"]["custom"], custom)
        self.save("custom")
        custom.unlink()
        self.save("custom", enabled=False)
        self.assertEqual(self.v.open("phare", silent)["java"]["restored"].read_bytes(), test_vestiaire.skin("tenue"))
        self.save("custom")
        self.a._created -= 901
        with patch.object(auth, "refresh", return_value=replace(self.user, name="Nouveau")):
            game = self.play("phare")
        link = self.c.profile("phare") / "CustomSkinLoader/LocalSkin/skins"
        self.assertEqual((link / "Nouveau.png").read_bytes(), test_vestiaire.skin("tenue"))
        self.assertEqual((link / "Joueur1.png").read_bytes(), self.f.mock_data["mage.png"])
        game.close()
        self.assertFalse((link / "Nouveau.png").exists())

    def test_stale_selection_and_missing_model_preserve_active_batch(self):
        self.save("panda")
        state = self.v.current("classic")
        with self.assertRaises(ValueError):
            self.save("absent")
        self.a.select(False)
        with self.assertRaises(ValueError):
            self.save("mage")
        self.assertEqual(state, self.v.current("classic"))

    def test_interrupted_game_is_recovered_but_foreign_link_is_preserved(self):
        self.save("panda")
        self.f.launch_env("classic")
        self.link.unlink()
        self.link.symlink_to(self.c.render_root / ".session/.skins-java-interrompu")
        self.a.select(False)
        self.f.launch_env("classic")
        self.assertEqual((self.link / "Joueur1.png").read_bytes(), self.f.mock_data["mage.png"])
        self.link.unlink()
        external = self.c.storage / ".skins-java-externe"
        self.link.symlink_to(external)
        with self.assertRaisesRegex(ValueError, "déjà utilisé"):
            self.f.launch_env("classic")
        self.assertEqual(self.link.readlink(), external)

    def test_loader_fallback_addition_only_for_generated_config(self):
        self.save(None)
        self.f.launch_env("classic")
        path = self.c.storage / "CustomSkinLoader/CustomSkinLoader.json"
        settings = json.loads(path.read_text())
        self.assertEqual([s["type"] for s in settings["loadlist"]], ["Legacy", "GameProfile"])
        settings["loadlist"].pop()
        settings["loadlist"][0].update(cape="LocalSkin/capes/{USERNAME}.png", elytra="LocalSkin/elytras/{USERNAME}.png")
        settings["cacheExpiry"] = 100
        path.write_text(json.dumps(settings))
        self.f.launch_env("classic")
        migrated = json.loads(path.read_text())
        self.assertEqual(migrated["cacheExpiry"], 100)
        self.assertEqual(migrated["loadlist"][-1]["type"], "GameProfile")
        settings["loadlist"][0]["skin"] = "MesSkins/{USERNAME}.png"
        path.write_text(json.dumps(settings))
        self.f.launch_env("classic")
        self.assertEqual(path.read_text(), json.dumps(settings))
