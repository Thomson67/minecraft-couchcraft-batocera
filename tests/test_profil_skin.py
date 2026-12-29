"""Choix par manette et envoi simulé. Aucun compte réel, aucun accès réseau."""
from dataclasses import replace
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

import comptes
import langues
import microsoft_auth as auth
import skin_java_ui as java
import test_comptes
import vestiaire_ui as ui


def wardrobe():
    return dict(names=["Alex", "Guest"], enabled=False, choices={"Alex": "first", "Guest": "second"},
                skins=[dict(id=key, pack="Pack", label=key, path=Path(key + ".png"))
                       for key in ("first", "second")],
                java=dict(name="Alex", choice=None))


class JavaRow(unittest.TestCase):
    def test_java_active_without_affecting_the_local_namesake(self):
        data = wardrobe()
        form = ui.Selection(data)
        form.command("down")
        self.assertTrue(form.on_java)
        self.assertFalse(form.can_upload)
        self.assertIsNone(form.command("update"))
        form.command("activate")
        self.assertEqual(form.grid.keys, (None, "first", "second"))
        self.assertIsNone(form.command("update"))  # Pack suivant, jamais un envoi
        form.command("tile:2")
        self.assertTrue(form.can_upload)
        self.assertEqual(form.command("update"), "review_upload")
        self.assertEqual(form.command("play"), "apply")
        self.assertEqual(form.values, dict(enabled=True, choices=data["choices"],
                                           java=dict(name="Alex", choice="second")))
        form.command("down")
        self.assertFalse(form.on_java)
        self.assertFalse(form.can_upload)
        self.assertIsNone(form.command("update"))
        form.command("up")
        form.command("activate")
        form.command("tile:0")
        self.assertIsNone(form.values["java"]["choice"])
        self.assertEqual(form.values["choices"], data["choices"])
        self.assertFalse(form.can_upload)

    def test_custom_model_restored_and_local_only(self):
        data = wardrobe()
        data["java"].update(choice="previous", restored=Path("saved.png"), custom=Path("custom.png"))
        form = ui.Selection(data)
        self.assertEqual(form.models[form.java]["previous"]["path"], Path("saved.png"))
        self.assertEqual(form.models[form.java]["custom"]["path"], Path("custom.png"))
        self.assertNotIn("previous", form.models["Alex"])
        del data["java"]
        form = ui.Selection(data)
        form.command("down")
        self.assertEqual(form.names, data["names"])
        self.assertNotIn("java", form.values)
        self.assertIsNone(form.command("update"))

    def test_label_translations(self):
        for code in langues.LANGUAGES:
            if code == "fr":
                continue
            t = langues.Text(code)
            for label in (*java.MESSAGES.values(), "Envoyer", "Profil Java", "Skin du compte",
                          "Bras fins", "Bras classiques", "Appliquer en local"):
                self.assertIn(label, t.lookup)


class Confirmation(unittest.TestCase):
    def setUp(self):
        self.panel = panel = ui.Panel.__new__(ui.Panel)
        panel.widget, panel.accounts, panel.changed = Mock(), Mock(), Mock()
        panel.accounts.skin_identity.return_value = ("Alex", "uuid")
        panel._refresh = Mock()
        panel.idle_add = lambda func, *args: func(*args)
        self.src = Mock()
        self.src.get_height.return_value = 64
        self.src.get_has_alpha.return_value = False
        self.enterContext(patch.object(ui, "_read_skin", return_value=self.src))
        self.png = self.enterContext(patch.object(java, "pixels", return_value=b"preview"))
        self.enterContext(patch.object(java.threading, "Thread", lambda target, daemon: Mock(start=target)))
        panel.show(wardrobe())
        panel.command("right")
        panel.command("update")

    def test_confirm_every_time_and_only_upload_reviewed_image(self):
        p = self.panel
        self.assertFalse(p.review.send_selected)
        self.assertEqual(p.review.variant, "classic")
        p.command("play")
        p.command("update")
        p.command("activate")
        self.assertIsNone(p.review)
        p.accounts.upload_skin.assert_not_called()
        p.command("update")
        p.command("down")
        p.command("left")
        self.assertFalse(p.review.send_selected)
        self.assertEqual(p.review.variant, "slim")
        p.command("down")
        self.png.return_value = b"changed"
        p.command("activate")
        self.assertEqual(p.review.state, "success")
        self.assertEqual(p.accounts.upload_skin.call_args.args[:3], (("Alex", "uuid"), b"preview", "slim"))
        self.assertEqual(p.values["java"]["choice"], "first")
        p.command("send_upload")
        p.command("activate")
        self.assertIsNone(p.review)
        p.command("update")
        self.assertFalse(p.review.send_selected)
        p.command("back")
        self.assertEqual(p.command("play"), "apply")
        p.accounts.upload_skin.assert_called_once()

    def test_single_click_on_send_and_ignore_duplicate_while_waiting(self):
        p = self.panel
        queue = []
        p.idle_add = lambda *args: queue.append(args)
        p.command("send_upload")
        for key in ("activate", "play", "down", "send_upload", "update", "back"):
            p.command(key)
        self.assertEqual(p.review.state, "sending")
        p.accounts.upload_skin.assert_called_once()
        (done, review, *args), = queue
        p.hide()
        done(review, *args)
        self.assertIsNone(p.review)
        p.changed.assert_not_called()

    def test_old_skins_classic_only_and_no_hidden_retry_on_failure(self):
        p = self.panel
        p.command("back")
        self.src.get_height.return_value = 32
        p.command("update")
        p.command("right")
        self.assertEqual(p.review.variant, "classic")
        p.accounts.upload_skin.side_effect = auth.AuthError("skin_rejected", 403)
        p.command("down")
        p.command("activate")
        self.assertEqual((p.review.state, p.review.status), ("skin_rejected", 403))
        p.command("send_upload")
        p.command("back")
        self.assertIsNone(p.review)
        p.accounts.upload_skin.assert_called_once()

    def test_invalid_image_cannot_be_submitted(self):
        p = self.panel
        p.command("back")
        self.png.side_effect = ValueError
        p.command("update")
        self.assertEqual(p.review.state, "skin_invalid")
        p.command("send_upload")
        p.accounts.upload_skin.assert_not_called()


class AccountBinding(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.a = comptes.Accounts(Path(work.name), Path(work.name) / "run")
        self.cancel = threading.Event()
        self.session = replace(test_comptes.example(), client_id=self.a.client)
        with patch.object(auth, "login", return_value=self.session):
            self.a.login(None, self.cancel)
        self.identity = self.a.skin_identity()
        self.upload = self.enterContext(patch.object(auth, "upload_skin"))
        self.enterContext(patch.object(auth, "_request", side_effect=AssertionError))

    def test_renew_before_upload_same_identity_only(self):
        self.a._created -= 901
        renewed = replace(self.session, token="renewed")
        with patch.object(auth, "refresh", return_value=renewed):
            self.a.upload_skin(self.identity, b"example", "slim", self.cancel)
        self.upload.assert_called_once_with(renewed, b"example", "slim", self.cancel)

    def test_profile_changed_since_confirmation_never_uploads(self):
        self.a._created -= 901
        with patch.object(auth, "refresh", return_value=replace(self.session, name="NewName")):
            with self.assertRaisesRegex(auth.AuthError, "skin_account"):
                self.a.upload_skin(self.identity, b"x", "classic", self.cancel)
        self.a.select(False)
        self.assertIsNone(self.a.skin_identity())
        with self.assertRaisesRegex(auth.AuthError, "skin_account"):
            self.a.upload_skin(self.identity, b"x", "classic", self.cancel)
        self.upload.assert_not_called()
