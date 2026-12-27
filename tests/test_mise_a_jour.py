"""Mises à jour du lanceur sur un faux dépôt Github, sans réseau ni compte."""
import hashlib
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import catalogue_port
import mise_a_jour as maj


OLD = "1" * 40
NEW = "2" * 40
SCRIPT = b"""
from pathlib import Path
import os, sys
root = Path.cwd().parent
assert os.path.samestat(os.fstat(int(os.environ["COUCHCRAFT_PARENT_LOCK"])), (root / "minecraft.lock").stat())
assert Path("interface/lang.json").read_bytes() == b"{}"
(root / "invocation").write_text(" ".join(sys.argv[1:]))
"""
FILES = {"catalogue_port.py": SCRIPT, "interface/lang.json": b"{}"}


def tree(files):
    return {"truncated": False, "tree": [
        {"type": "blob", "mode": "100644", "path": name, "size": len(data),
         "sha": hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()}
        for name, data in files.items()]}


def archive(files, link=False):
    data = BytesIO()
    with ZipFile(data, "w") as z:
        prefix = maj.REPO.split("/")[1] + "-" + NEW + "/"
        z.writestr(prefix, b"")
        for path, content in files.items():
            entry = ZipInfo(prefix + path)
            if link:
                entry.external_attr = 0o120777 << 16
            z.writestr(entry, content)
    return data.getvalue()


class Update(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.base = catalogue_port.load_base()
        self.base.ROOT = self.root
        self.source = self.root / (".catalogue-" + "0" * 32)
        self.source.mkdir()
        (self.root / "bibliotheque").symlink_to(self.source.name)
        self.invocation = self.root / "invocation"
        (self.source / "catalogue_port.py").write_bytes(b"old")
        self.install()
        self.data = archive(FILES)
        self.compare = f"compare/{OLD}...{NEW}?per_page=1&page=2"
        self.responses = {
            "git/ref/heads/test/catalogue": {"object": {"type": "commit", "sha": NEW}},
            "releases/latest": {"tag_name": "v1.0.1", "draft": False, "prerelease": False},
            "git/ref/tags/v1.0.0": {"object": {"type": "commit", "sha": OLD}},
            "git/ref/tags/v1.0.1": {"object": {"type": "tag", "sha": "3" * 40}},
            "git/tags/" + "3" * 40: {"object": {"type": "commit", "sha": NEW}},
            self.compare: {"status": "ahead", "merge_base_commit": {"sha": OLD}},
            f"git/trees/{NEW}?recursive=1": tree(FILES),
        }
        def get(url, limit, timeout):
            if url == f"https://codeload.github.com/{maj.REPO}/zip/{NEW}":
                return self.data
            prefix = f"https://api.github.com/repos/{maj.REPO}/"
            self.assertTrue(url.startswith(prefix))
            return json.dumps(self.responses[url[len(prefix):]]).encode()
        download = patch.object(maj, "_download", side_effect=get)
        self.download = download.start()
        self.addCleanup(download.stop)

    def install(self, channel="test/catalogue", revision=OLD):
        (self.source / "manifest.json").write_text(json.dumps({
            "files": ["catalogue_port.py"], "channel": channel, "revision": revision,
            "hashes": {"catalogue_port.py": hashlib.sha256(b"old").hexdigest()}}))

    def check(self, force=True):
        with self.base.session_lock(self.root) as lock:
            return maj.check(self.base, self.source, force=force, lock=lock)

    def test_test_channel_pinned_verified_install_with_lock(self):
        self.assertTrue(self.check(False))
        self.assertEqual(self.invocation.read_text(), f"actualiser-port-interne {NEW} --canal test/catalogue")
        self.assertEqual(self.download.call_count, 4)
        self.download.reset_mock()
        self.assertFalse(self.check(False))
        self.download.assert_not_called()
        self.assertTrue(self.check())

    def test_stable_only_follows_published_release_including_annotated_tag(self):
        self.install("stable", "v1.0.0")
        self.assertTrue(self.check())
        self.assertEqual(self.invocation.read_text(), f"actualiser-port-interne {NEW} --canal stable")
        self.assertFalse(any("heads/" in call.args[0] for call in self.download.call_args_list))
        self.install("stable", "v1.0.1")
        self.assertFalse(self.check())
        for field in ("draft", "prerelease"):
            self.responses["releases/latest"][field] = True
            with self.assertRaises(ValueError):
                self.check()
            self.responses["releases/latest"][field] = False

    def test_no_downgrade_or_untrusted_ref(self):
        for channel, revision in (("test", OLD), ("stable", ""), ("test/catalogue", "../main")):
            self.install(channel, revision)
            with self.assertRaises(ValueError):
                self.check()
        self.download.assert_not_called()
        self.install()
        for state in ("behind", "diverged"):
            self.responses[self.compare]["status"] = state
            with self.assertRaisesRegex(ValueError, "Historique"):
                self.check()
        self.assertFalse(self.invocation.exists())

    def test_disable_and_force_and_offline(self):
        self.assertTrue(maj.enabled(self.base))
        maj.set_enabled(self.base, False)
        self.assertFalse(maj.enabled(self.base))
        self.assertFalse(self.check(False))
        self.download.assert_not_called()
        self.install(revision=NEW)
        self.assertFalse(self.check())
        self.download.assert_called_once()
        maj.set_enabled(self.base, True)
        stamp = self.root / maj.STAMP
        os.utime(stamp, (1, 1))
        self.download.side_effect = OSError("offline")
        with patch("sys.stderr", new_callable=StringIO) as log:
            self.assertFalse(self.check(False))
            self.assertIn("offline", log.getvalue())
        self.download.reset_mock()
        self.assertFalse(self.check(False))
        self.download.assert_not_called()
        with self.assertRaisesRegex(ValueError, "offline"):
            self.check()
        self.assertFalse(self.invocation.exists())

    def test_local_changes_prevent_install(self):
        extra = self.source / "personal.py"
        extra.write_text("custom")
        with self.assertRaisesRegex(ValueError, "personnalisé"):
            self.check()
        extra.unlink()
        (self.source / "catalogue_port.py").write_bytes(b"mod")
        with self.assertRaisesRegex(ValueError, "personnalisé"):
            self.check()
        self.assertFalse(self.invocation.exists())

    def test_bad_zip_traversal_symlinks_missing_and_edited_file(self):
        for data in (b"incorrect", archive({**FILES, "../oops": b"bad"}), archive(FILES, link=True),
                     archive({"catalogue_port.py": SCRIPT}), archive({**FILES, "interface/lang.json": b"[]"})):
            self.data = data
            with self.assertRaises(ValueError):
                self.check()
            self.assertFalse((self.root / "oops").exists())
            self.assertFalse(self.invocation.exists())

    def test_archive_matching_unsafe_tree_still_rejected(self):
        for name in ("/tmp/absolute", "../oops", "nested/../../oops", "nested\\..\\oops"):
            unsafe = {**FILES, name: b"bad"}
            self.responses[f"git/trees/{NEW}?recursive=1"] = tree(unsafe)
            self.data = archive(unsafe)
            with self.assertRaisesRegex(ValueError, "Git inattendu"):
                self.check()
            self.assertFalse(self.invocation.exists())


class Integration(unittest.TestCase):
    """Exerce le vrai point d'entrée après copie d'une installation Batocera isolée."""
    def test_internal_switch_preserves_world_and_channel(self):
        import test_catalogue as fixtures
        import sys
        import subprocess
        import shutil
        f = fixtures.Profiles("runTest")
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.addCleanup(f.tearDown)
        b = f.base
        with patch("builtins.print"):
            catalogue_port.install(b, channel=maj.TEST, revision=OLD)
        link = b.ROOT / 'bibliotheque'
        old = link.resolve()
        marker = f.c.render_root / 'global.json'
        marker.write_text('{"preset":"realistic"}')
        unchanged = f.entry.read_bytes()
        new = f.root / "source"
        shutil.copytree(old, new)
        # Utiliser les chemins de la fixture et ne jamais appeler le port de la machine.
        code = """
import catalogue_port as p, sys
from pathlib import Path
b = p.load_base()
b.ROOT, b.PORTS, b.GAME_STORAGE = map(Path, sys.argv[1:4])
p.load_base = lambda: b
p.platform.machine = lambda: 'x86_64'
p.shutil.which = lambda x: 'yes'
del sys.argv[1:4]
p.main()
"""
        with b.session_lock(b.ROOT) as lock:
            fd = lock.fileno()
            cmd = [sys.executable, "-B", "-c", code, b.ROOT, b.PORTS, b.GAME_STORAGE,
                   "actualiser-port-interne", NEW, "--canal", maj.TEST]
            def run():
                return subprocess.run(cmd, env=dict(os.environ, COUCHCRAFT_PARENT_LOCK=str(fd)),
                                      pass_fds=(fd,), capture_output=True, cwd=new, timeout=30)
            (new / "interface/guide-es.json").unlink()
            self.assertNotEqual(run().returncode, 0)
            self.assertEqual(link.resolve(), old)
            shutil.copyfile(old / "interface/guide-es.json", new / "interface/guide-es.json")
            result = run()
            self.assertEqual(result.returncode, 0, result.stderr)
            with self.assertRaises(ValueError):
                with b.session_lock(b.ROOT):
                    self.fail("verrou libéré trop tôt")
        self.assertNotEqual(link.resolve(), old)
        state = json.loads((link / 'manifest.json').read_text())
        self.assertEqual(state["channel"], maj.TEST)
        self.assertEqual(state["revision"], NEW)
        maj._unchanged(b, link.resolve(), state)
        self.assertEqual(unchanged, f.entry.read_bytes())
        self.assertEqual(marker.read_text(), '{"preset":"realistic"}')
