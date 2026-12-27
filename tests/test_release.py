"""L'installateur distribué doit ouvrir le catalogue, y compris depuis l'ancien install.sh."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

import catalogue_port
import guide
from tools import build_release


class Release(unittest.TestCase):
    def test_self_contained_catalogue(self):
        with tempfile.TemporaryDirectory() as work:
            package = Path(work) / catalogue_port.CORE
            build_release.build(package)
            first = package.read_bytes()
            build_release.build(package)
            self.assertEqual(package.read_bytes(), first)
            with ZipFile(package) as archive:
                for path in catalogue_port.FILES:
                    self.assertEqual(archive.read(path), (catalogue_port.SOURCE / path).read_bytes())
            with self.assertRaises(ValueError):
                build_release.build(catalogue_port.SOURCE / catalogue_port.CORE)

    def test_ssh_entrypoint_and_archive(self):
        root = catalogue_port.SOURCE
        self.assertIn("/main/install.sh", guide.INSTALL)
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
