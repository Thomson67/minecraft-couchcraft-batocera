"""Canal de test en SSH, paquet autonome et migration vers la stable."""
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue_port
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
        self.assertIn("/main/install.sh", guide.INSTALL)
        self.assertTrue(mise_a_jour.TAG.fullmatch(catalogue_port.RELEASE))
        self.assertTrue((root / "releases" / (catalogue_port.RELEASE + ".md")).is_file())
        with tempfile.TemporaryDirectory() as work:
            tmp = Path(work)
            fixture = tmp / "package.tar.gz"
            app = tmp / "stable"
            app.mkdir()
            (app / "catalogue_port.py").write_text("""
import sys
from pathlib import Path
assert sys.argv[1:] == ["installer", "--canal", "test/catalogue", "--revision", "f"*40]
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
      https://api.github.com/repos/Thomson67/minecraft-couchcraft-batocera/git/ref/heads/test/catalogue) action=ref ;;
      https://codeload.github.com/Thomson67/minecraft-couchcraft-batocera/tar.gz/ffffffffffffffffffffffffffffffffffffffff) action=archive ;;
      -o) shift; dest=$1 ;;
    esac
    shift
done
if [ "$action" = ref ]; then
    echo '{"object":{"type":"commit","sha":"ffffffffffffffffffffffffffffffffffffffff"}}' > "$dest"
else
    cp "$FIXTURE" "$dest"
fi
""")
            curl.chmod(0o755)
            env = dict(os.environ, PATH=str(tmp) + os.pathsep + os.environ["PATH"], FIXTURE=str(fixture))
            for script in ("install.sh", "install-catalogue.sh"):
                content = (root / script).read_bytes()
                self.assertNotIn(b"refs/heads/", content)
                self.assertIn(b"test/catalogue", content)
                result = subprocess.run(["bash"], input=content, env=env, cwd=tmp,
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
        before = {p: p.read_bytes() for p in (fixture.original, fixture.player, options)}
        with patch("builtins.print"):
            catalogue_port.install(b, channel=mise_a_jour.TEST, revision="a"*40)
            catalogue_port.install(b)
        current = (b.ROOT / "bibliotheque").resolve()
        state = json.loads((current / "manifest.json").read_bytes())
        self.assertEqual((state["channel"], state["revision"]), ("stable", catalogue_port.RELEASE))
        mise_a_jour._unchanged(b, current, state)
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)
        latest = dict(tag_name=catalogue_port.RELEASE, draft=False, prerelease=False)
        with patch.object(mise_a_jour, "_api", return_value=latest) as api:
            self.assertIsNone(mise_a_jour._target(state["channel"], state["revision"]))
            api.assert_called_once_with("releases/latest")
