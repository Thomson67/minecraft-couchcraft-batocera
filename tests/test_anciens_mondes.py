"""Reprise des mondes des quatre anciennes fiches d’apparence sans changer les originaux."""
import unittest
from unittest.mock import patch

import anciens_mondes
import test_catalogue as fixtures


class OldSaves(unittest.TestCase):
    def setUp(self):
        f = fixtures.Profiles("runTest")
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.addCleanup(f.tearDown)
        self.manager = f.c
        self.saves = f.classic / "saves"

    def world(self, key, name="Monde"):
        profile = self.manager.profiles / key
        path = profile / "saves" / name
        path.mkdir(parents=True)
        (profile / ".catalogue-v1").touch()
        (path / "level.dat").write_bytes(key.encode())
        (path / "region").mkdir()
        (path / "region/r.0.0.mca").write_bytes(b"terrain")
        return path

    @patch("builtins.print")
    def test_update_then_reinstall_keeps_progress_and_originals(self, _):
        original = {key: self.world(key) for key in ("skins", "faithful", "staytrue", "mario")}
        self.world("ferme")
        taken = self.saves / "[Faithful 32x] Monde"
        taken.mkdir()
        (taken / "level.dat").write_bytes(b"classic")
        fixtures.port.install(self.manager.base)
        copies = [p for p in self.saves.iterdir() if p != taken and p.is_dir()]
        self.assertEqual(len(copies), 4)
        for copy in copies:
            source = original[(copy / "level.dat").read_text()]
            self.assertFalse(copy.is_symlink())
            self.assertEqual((copy / "region/r.0.0.mca").read_bytes(), b"terrain")
            (copy / "level.dat").write_bytes(b"new")
            self.assertNotEqual((source / "level.dat").read_bytes(), b"new")
        copies[0] = copies[0].rename(self.saves / "Renommé")
        fixtures.port.install(self.manager.base)
        self.assertEqual({p for p in self.saves.iterdir() if p.is_dir()}, {*copies, taken})
        self.assertEqual((taken / "level.dat").read_bytes(), b"classic")
        self.assertTrue(all((p / "level.dat").read_bytes() == b"new" for p in copies))
        self.assertTrue(all((p / "level.dat").read_text() == k for k, p in original.items()))

    @patch("builtins.print")
    def test_incomplete_copy_and_missing_receipt_are_recoverable(self, _):
        source = self.world("skins")
        with patch("anciens_mondes.shutil.copytree", side_effect=OSError("disque plein")):
            anciens_mondes.recover(self.manager)
        self.assertFalse(any(p.is_dir() for p in self.saves.iterdir()))
        with patch.object(self.manager.base, "write_atomic", side_effect=OSError("interruption")):
            anciens_mondes.recover(self.manager)
        dest = self.saves / "[Skins locaux] Monde"
        (dest / "level.dat").write_bytes(b"progress")
        anciens_mondes.recover(self.manager)
        self.assertEqual([p for p in self.saves.iterdir() if p.is_dir()], [dest])
        self.assertEqual((dest / "level.dat").read_bytes(), b"progress")
        self.assertEqual((source / "level.dat").read_bytes(), b"skins")

    @patch("builtins.print")
    def test_foreign_directories_and_symlinks_are_not_imported(self, _):
        foreign = self.world("faithful")
        (foreign.parent.parent / ".catalogue-v1").unlink()
        world = self.world("skins")
        (world / "link").symlink_to(foreign, target_is_directory=True)
        (world.parent / "outside").symlink_to(foreign, target_is_directory=True)
        (self.manager.profiles / "staytrue").symlink_to(world.parent.parent, target_is_directory=True)
        anciens_mondes.recover(self.manager)
        self.assertFalse(any(p.is_dir() for p in self.saves.iterdir()))
        self.assertEqual((foreign / "level.dat").read_bytes(), b"faithful")
        self.assertTrue((world / "link").is_symlink())
