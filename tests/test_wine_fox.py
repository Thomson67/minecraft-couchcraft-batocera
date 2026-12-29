"""Contrôles du catalogue Wine Fox sans réseau, sans redistribuer le mod."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

import bpm_install as bpm
import catalogue_port
import modeles_3d as models
import vestiaire_ui as ui
import wine_fox as fox
import ysm_collection
from test_bpm_install import Reply
from test_vestiaire_3d_ui import wardrobe


class WineFox(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.manager = SimpleNamespace(folder=root, imports=root / "imports", storage=root)
        self.manager.imports.mkdir()
        self.original = self.manager.imports / bpm.SOURCE_NAME
        self.cache = root / "vestiaire/cache" / fox.CACHE
        self.net = self.enterContext(patch("plages_github.HTTPSConnection"))
        self.http = self.net.return_value
        self.progress = Mock()

    def fixture(self):
        # Reproduit les 22 répertoires, les 28 effets et 26 autres fichiers Ogg factices.
        raw = BytesIO()
        ranges = []
        with ZipFile(raw, "w") as z:
            start = raw.tell()
            for index, key in enumerate(fox.MODELS):
                base = fox.PREFIX + key + "/"
                z.writestr(base + "ysm.json", b'{"spec":2}')
                z.writestr(base + "models/main.json", key.encode())
                z.writestr(base + "animations/step.json", b'{"animations":{"walk":{}}}')
                if index < 6:
                    z.writestr(base + "sounds/def1.ogg", b"effect")
                z.writestr(base + "sounds/fly_on.ogg", b"effect")
                ranges.append((start, raw.tell()))
                z.writestr(base + "sounds/dooble.ogg", b"excluded")
                if index < 4:
                    z.writestr(base + "sounds/owo.ogg", b"excluded")
                start = raw.tell()
                if key == "14_momo":
                    z.writestr(base + "animations/tlm.animation.json", b'{"effect": "minecraft:music_disc.strad"}')
                z.writestr(base + "LICENSE", b"author")
            ranges.append((start, raw.tell()))
            z.writestr("trailer", b"other")
            start = raw.tell()
        data = raw.getvalue()
        ranges.append((start, len(data)))
        blocks = tuple((a, b, sha256(data[a:b]).hexdigest()) for a, b in ranges)
        self.enterContext(patch.object(fox, "_RANGES", blocks))
        self.enterContext(patch.multiple(bpm, SOURCE_SIZE=len(data), SOURCE_SHA256=sha256(data).hexdigest()))
        target = self.manager.folder / "result.zip"
        fox._assemble(BytesIO(data), target)
        self.enterContext(patch.multiple(fox, SIZE=target.stat().st_size,
                                        SHA256=sha256(target.read_bytes()).hexdigest()))
        self.http.getresponse.side_effect = [Reply(data[a:b], a, len(data)) for a, b in ranges]
        return data

    def test_locked_ranges_reject_full_body_and_never_request_the_gaps(self):
        self.assertEqual(len(fox._RANGES), 20)
        self.assertEqual(sum(b-a for a, b, _ in fox._RANGES), 10507615)
        self.assertEqual(fox._RANGES[0][0], bpm._RANGES[0][1])
        self.assertEqual(fox._RANGES[-2][1], bpm._RANGES[1][0])
        self.assertEqual(fox._RANGES[-1][:2], (36148186, bpm.SOURCE_SIZE))
        for (start, end, digest), (following, _, _) in zip(fox._RANGES, fox._RANGES[1:]):
            self.assertTrue(start < end < following)
            self.assertRegex(digest, r"^[a-f0-9]{64}$")
        whole = Reply(b"unexpected", 0, bpm.SOURCE_SIZE, status=200)
        self.http.getresponse.return_value = whole
        with self.assertRaisesRegex(ValueError, "interrompu"):
            fox.prepare(self.manager, self.progress)
        whole.read.assert_not_called()
        self.assertFalse(self.cache.exists())

    def test_selective_cache_portraits_and_verified_local_priority(self):
        data = self.fixture()
        self.assertEqual([x["id"] for x in fox.panel(self.manager, models.EMPTY)], [fox.ACTION])
        self.net.assert_not_called()
        with patch("wine_fox.render", side_effect=lambda jar, path, out: out.write_bytes(b"png")) as draw:
            items = fox.install(self.manager, self.progress)
            self.assertEqual(len(items), 22)
            self.assertEqual(fox.panel(self.manager, models.EMPTY)[1:], items)
            self.assertEqual(draw.call_count, 22)
        self.assertEqual([x.kwargs["headers"]["Range"] for x in self.http.request.call_args_list],
                         [f"bytes={a}-{b-1}" for a, b, _ in fox._RANGES])
        with ZipFile(self.cache) as cache:
            self.assertEqual(sum(name.endswith(".ogg") for name in cache.namelist()), 28)
            self.assertFalse(any(b"excluded" in cache.read(k) for k in cache.namelist()))
        for key in fox.MODELS:
            with ZipFile(BytesIO(fox.pack(self.cache, key))) as model:
                self.assertEqual(model.read("models/main.json"), key.encode())
                self.assertEqual(model.read("sounds/fly_on.ogg"), b"effect")
                self.assertEqual(model.read("LICENSE"), b"author")
                self.assertIn(b"walk", model.read("animations/step.json"))
                if key == "14_momo":
                    self.assertEqual(model.read("animations/tlm.animation.json"), b'{"effect": ""}')
        self.net.reset_mock()
        self.original.write_bytes(data)
        self.assertEqual(fox.prepare(self.manager, None), self.original)
        self.assertEqual(self.original.read_bytes(), data)
        self.original.write_bytes(b"X"+data[1:])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            fox.prepare(self.manager, self.progress)
        self.original.unlink()
        self.assertEqual(fox.prepare(self.manager, None), self.cache)
        self.net.assert_not_called()

    def test_damaged_download_no_loss_and_offline_recovery(self):
        self.fixture()
        self.cache.parent.mkdir(parents=True)
        self.cache.write_bytes(b"prior")
        self.http.getresponse.side_effect = TimeoutError("signed-URL")
        with self.assertRaisesRegex(ValueError, "interrompu") as e:
            fox.install(self.manager, self.progress)
        self.assertNotIn("signed-URL", str(e.exception))
        self.assertEqual(self.cache.read_bytes(), b"prior")
        self.assertEqual(list(self.cache.parent.iterdir()), [self.cache])
        self.net.reset_mock()
        rows = list(fox.MODELS)[:4]
        self.assertEqual(ui.ModelGrid(models.panel(self.manager, {"modeles_3d":rows})).selected, rows)
        with self.assertRaisesRegex(ValueError, "vestiaire"):
            fox.prepare(self.manager, None)
        self.cache.unlink()
        self.cache.symlink_to(self.original)
        with self.assertRaisesRegex(ValueError, "lien"):
            fox.prepare(self.manager, self.progress)
        self.net.assert_not_called()

    def test_full_body_upgrade_reuses_local_pack_and_keeps_saved_sta(self):
        self.original.write_bytes(self.fixture())
        old = self.cache.parent / "wine-fox-1.1.6-portraits"
        old.mkdir(parents=True)
        for key in fox.MODELS:
            (old / (key + ".png")).write_bytes(b"old")
        rows = ["08_sta", "01_taisho_maid", "", "22_elf"]
        with patch("wine_fox.render", side_effect=lambda jar, path, out: out.write_bytes(b"new")) as draw:
            items = fox.panel(self.manager, rows)
            self.assertEqual(draw.call_count, 22)
            self.assertEqual(items[0]["preview"], items[1]["preview"])
            sta = next(item for item in items if item["id"] == rows[0])
            self.assertEqual(sta["name"], "Star Bai (Sta)")
            self.assertEqual(sta["preview"].read_bytes(), b"new")
            self.assertEqual((old / "08_sta.png").read_bytes(), b"old")
            draw.reset_mock()
            with patch("wine_fox.ZipFile") as archive:
                self.assertEqual(fox.panel(self.manager, rows), items)
                archive.assert_not_called()
                draw.assert_not_called()
            sta["preview"].unlink()
            self.assertEqual(fox.panel(self.manager, rows), items)
            self.assertEqual(draw.call_count, 1)
            self.assertEqual(draw.call_args.args[1], fox.PREFIX + "08_sta/")
        self.net.assert_not_called()

    def test_four_players_install_keeps_pending_slots_and_personal_imports(self):
        initial = models.panel(self.manager, {})
        (self.manager.storage / "skins/mes-modeles-3d/perso.ysm").write_bytes(b"personal")
        data = wardrobe()
        data["modeles_3d"] = models.panel(self.manager, {})
        personal = data["modeles_3d"]["items"][-1]["id"]
        form = ui.Selection(data)
        form.command("avatars")
        grid = form.avatars
        self.assertEqual(grid.count, 5 + len(ysm_collection.MODELS))
        form.command("tile:2")
        form.command("pack")
        form.command("left")  # Dernière case, modèle personnel.
        form.command("activate")
        form.command("pack")
        self.assertEqual(form.command("tile:5"), "wine_fox")
        self.assertEqual(form.values["modeles_3d"], ["rodeuse", personal, "", ""])
        self.assertNotIn(fox.ACTION, grid.selected)
        grid.add_fox(fox._items())
        self.assertEqual(grid.count, 27 + len(ysm_collection.MODELS))
        self.assertEqual((grid.player, grid.page, grid.cursor), (2, 1, 6))
        form.command("activate")
        form.command("pack")
        form.command("tile:5")
        self.assertEqual(grid.cursor, 6)
        for _ in range(3):
            form.command("page_down")
        form.command("tile:3")
        expected = ["rodeuse", personal, "01_taisho_maid", "22_elf"]
        self.assertEqual(form.values["modeles_3d"], expected)
        self.assertEqual(form.command("play"), "apply")
        self.assertEqual(models.selected(form.values), expected)
        self.assertEqual(grid.keys[-1], personal)
        self.assertEqual(len(initial["items"]), 5 + len(ysm_collection.MODELS))
        self.assertTrue({"wine_fox.py", "wine_fox_preview.py"} <= set(catalogue_port.FILES))
        with self.assertRaises(ValueError):
            models.selected(dict(modeles_3d=[fox.ACTION]*4))
        form.command("update")
        self.assertEqual(form.values["modeles_3d"], list(models.EMPTY))
        self.net.assert_not_called()
