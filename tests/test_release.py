"""L'archive, les deux commandes SSH et le paquet autonome installent la même stable."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue_port
import compte_memoire
import guide
import mise_a_jour
from tools import build_release


class Release(unittest.TestCase):
    def test_self_contained_catalogue(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            package = folder / catalogue_port.CORE
            build_release.release(folder)
            first = package.read_bytes()
            build_release.release(folder)
            self.assertEqual(package.read_bytes(), first)
            self.assertEqual((folder / "SHA256SUMS").read_text(),
                             f"{sha256(first).hexdigest()}  {package.name}\n")
            with ZipFile(package) as archive:
                for path in catalogue_port.FILES:
                    self.assertEqual(archive.read(path), (catalogue_port.SOURCE / path).read_bytes())
            with self.assertRaises(ValueError):
                build_release.build(catalogue_port.SOURCE / catalogue_port.CORE)
            with patch("subprocess.run") as launch:
                launch.return_value.returncode = 0
                with self.assertRaises(SystemExit) as exit_status:
                    runpy.run_path(str(package), run_name="__main__")
                self.assertEqual(exit_status.exception.code, 0)
                command, = launch.call_args.args
                self.assertEqual(command[1].name, catalogue_port.SCRIPT)
                self.assertEqual(command[2:], ["installer", "--canal", "stable", "--revision", catalogue_port.RELEASE])

    def test_ssh_entrypoint_and_archive(self):
        root = catalogue_port.SOURCE
        tag = catalogue_port.RELEASE
        self.assertIn("/main/install.sh", guide.INSTALL)
        self.assertTrue(mise_a_jour.TAG.fullmatch(tag))
        self.assertTrue((root / "releases" / (tag + ".md")).is_file())
        content = (root / "install.sh").read_text()
        self.assertEqual((root / "install-catalogue.sh").read_text(), content)
        self.assertNotIn("test/catalogue", content)
        commit = re.search(r"^    revision=([0-9a-f]{40})$", content, re.M)[1]
        with tempfile.TemporaryDirectory() as work:
            tmp = Path(work)
            fixture = tmp / "package.tar.gz"
            app = tmp / "stable"
            app.mkdir()
            (app / "catalogue_port.py").write_text(f"""
import sys
from pathlib import Path
assert sys.argv[1:] == ["installer", "--canal", "stable", "--revision", "{tag}"]
assert Path(__file__).with_name("comptes.py").is_file()
print("CATALOGUE OK")
""")
            (app / "comptes.py").touch()
            subprocess.run(["tar", "-czf", fixture, "stable"], cwd=tmp, check=True)
            curl = tmp / "curl"
            curl.write_text("""#!/bin/sh
set -eu
while [ "$#" -gt 0 ]; do
    case "$1" in
      https://*) [ "$1" = "$EXPECTED" ] && found=1 ;;
      -o) shift; dest=$1 ;;
    esac
    shift
done
[ "$found" = 1 ]
cp "$FIXTURE" "$dest"
""")
            curl.chmod(0o755)
            url = f"https://codeload.github.com/{mise_a_jour.REPO}/tar.gz/{commit}"
            env = dict(os.environ, PATH=str(tmp) + os.pathsep + os.environ["PATH"], FIXTURE=str(fixture), EXPECTED=url)
            for shell in ("bash", "sh"):
                result = subprocess.run([shell], input=content.encode(), env=env, cwd=tmp,
                                        capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(b"CATALOGUE OK", result.stdout)

    def test_move_from_test_to_stable_without_reset(self):
        import test_catalogue
        fixture = test_catalogue.Profiles("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        b = fixture.base
        options = fixture.c.render_root / "global.json"
        options.write_text('{"preset":"realistic","night":"bright","dof":"light"}')
        # L'installateur doit conserver le fichier de compte et ses attributs
        # sans tenter de le lire, de le migrer ou de le copier dans le port.
        account = b.ROOT / compte_memoire.DEVICE_DIR / compte_memoire.DEVICE_FILE
        account.parent.mkdir(mode=0o700)
        account.write_bytes(b"opaque test data")
        account.chmod(0o600)
        saved = account.stat()
        before = {p: p.read_bytes() for p in (fixture.original, fixture.player, options, account)}
        with patch("builtins.print"):
            catalogue_port.install(b, channel=mise_a_jour.TEST, revision="a"*40)
            catalogue_port.install(b)
        current = (b.ROOT / "bibliotheque").resolve()
        state = json.loads((current / "manifest.json").read_bytes())
        self.assertEqual((state["channel"], state["revision"]), ("stable", catalogue_port.RELEASE))
        mise_a_jour._unchanged(b, current, state)
        self.assertTrue(os.path.samestat(saved, account.stat()))
        self.assertEqual(account.stat().st_mode, saved.st_mode)
        self.assertFalse((current / compte_memoire.DEVICE_DIR).exists())
        self.assertTrue({"couchcraft-session.jar", "couchcraft-servers.jar", "couchcraft-memory.jar",
                         "couchcraft-reconnect.jar", "compte_memoire.py", "microsoft_auth.py",
                         "comptes_ui.py", "voxlink_fabric.py", "vestiaire.py", "vestiaire_ui.py",
                         "skin_java_ui.py", "couchcraft-models.jar", "couchcraft-motion.jar",
                         "couchcraft-effects.jar", "modeles_3d.py", "ysm_collection.py",
                         "preparation_jeu.py", "telechargements_jeu.py", "twilightforest.py",
                         "twilightforest-fr.json"} <= set(state["files"]))
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)
        latest = dict(tag_name=catalogue_port.RELEASE, draft=False, prerelease=False)
        with patch.object(mise_a_jour, "_api", return_value=latest) as api:
            self.assertIsNone(mise_a_jour._target(state["channel"], state["revision"]))
            api.assert_called_once_with("releases/latest")

    def test_move_from_test_keeps_separate_java_and_local_skins(self):
        import test_catalogue
        fixture = test_catalogue.Profiles("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        wardrobe = fixture.c.wardrobe
        with patch("builtins.print"):
            catalogue_port.install(fixture.base, channel=mise_a_jour.TEST, revision="a"*40)
        models = iter(wardrobe._included())
        local, java = next(models), next(models)
        names = wardrobe.players()
        values = dict(enabled=True, choices=dict.fromkeys(names, local["id"]),
                      java=dict(name=names[0], choice=java["id"]))
        with patch.object(wardrobe, "_identity", return_value=(names[0], "1"*32)):
            wardrobe.save("classic", values, test_catalogue.silent)
        folder = wardrobe.common / ".actif"
        skin = next((folder / "java").glob("*.png"))
        manifest = wardrobe.current("classic")
        with patch("builtins.print"), patch("microsoft_auth._request", side_effect=AssertionError):
            catalogue_port.install(fixture.base)
        self.assertEqual(wardrobe.current("classic"), manifest)
        self.assertEqual(skin.read_bytes(), java["path"].read_bytes())
        for name in names:
            self.assertEqual((folder / "skins" / (name + ".png")).read_bytes(), local["path"].read_bytes())

    def test_move_from_test_keeps_3d_slots_and_imports(self):
        import test_modeles_3d
        import modeles_3d
        fixture = test_modeles_3d.ModelSessions("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        with patch("builtins.print"):
            catalogue_port.install(fixture.f.base, channel=mise_a_jour.TEST, revision="a"*40)
        modeles_3d.panel(fixture.c, {})
        custom = fixture.c.storage / "skins/mes-modeles-3d/tenue.ysm"
        custom.write_bytes(b"personal model")
        imported = modeles_3d.panel(fixture.c, {})["items"][-1]["id"]
        rows = ["bonus-silver", "", imported, "mage"]
        fixture.save(rows)
        with patch("builtins.print"):
            catalogue_port.install(fixture.f.base)
        self.assertEqual(fixture.wardrobe.current("classic")["modeles_3d"], rows)
        session = Path(fixture.f.launch_env("classic")["COUCHCRAFT_MODELS_ROOT"])
        slots = (session / "slots.txt").read_text().splitlines()
        self.assertEqual([bool(slot) for slot in slots], [True, False, True, True])
        self.assertEqual((session / slots[2]).read_bytes(), custom.read_bytes())
