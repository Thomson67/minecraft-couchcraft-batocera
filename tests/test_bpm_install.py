"""Vérifier l'import local et les plages HTTPS sur un JAR factice, sans réseau."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile, ZipInfo

import bpm_install as bpm


class Reply(BytesIO):
    def __init__(self, data, start, size, status=206, **extra):
        super().__init__(data)
        self.status = status
        self.headers = {"Content-Length": str(len(data)),
                        "Content-Range": f"bytes {start}-{start+len(data)-1}/{size}", **extra}
        self.read = Mock(wraps=super().read)

    def getheader(self, name, default=None):
        return self.headers.get(name, default)


class InstallBPM(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.manager = SimpleNamespace(folder=root, imports=root / "imports")
        self.manager.imports.mkdir()
        self.original = self.manager.imports / bpm.SOURCE_NAME
        self.cached = root / "vestiaire" / "cache" / bpm.FILENAME
        self.https = self.enterContext(patch("plages_github.HTTPSConnection"))
        self.conn = self.https.return_value
        self.progress = Mock()

    def mini_jar(self):
        keep = {"fabric.mod.json": b'{"id":"better_player_model"}', "Example.class": b"code"}
        full, minimal = BytesIO(), BytesIO()
        with ZipFile(full, "w") as jar, ZipFile(minimal, "w") as out:
            jar.writestr("fabric.mod.json", keep["fabric.mod.json"])
            start = full.tell()
            jar.writestr(bpm._EXCLUDED, b"")
            jar.writestr(bpm._EXCLUDED + "bonus.bin", b"omit")
            end = full.tell()
            jar.writestr("Example.class", keep["Example.class"])
            for name, data in keep.items():
                item = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                out.writestr(item, data)
        self.full, self.minimal = full.getvalue(), minimal.getvalue()
        size = len(self.full)
        ranges = ((0, start, sha256(self.full[:start]).hexdigest()),
                  (end, size, sha256(self.full[end:]).hexdigest()))
        self.enterContext(patch.multiple(bpm, _RANGES=ranges, SOURCE_SIZE=size,
            SOURCE_SHA256=sha256(self.full).hexdigest(), SIZE=len(self.minimal),
            SHA256=sha256(self.minimal).hexdigest()))
        self.replies = [Reply(self.full[a:b], a, size) for a, b, _ in ranges]
        self.conn.getresponse.side_effect = self.replies

    def test_release_ranges_fixed_and_full_http_body_refused(self):
        self.assertEqual([(a, b) for a, b, _ in bpm._RANGES], [(0, 13808891), (33632896, 36404727)])
        whole = Reply(b"unexpected", 0, bpm.SOURCE_SIZE, status=200)
        self.conn.getresponse.return_value = whole
        with self.assertRaisesRegex(ValueError, "partiel"):
            bpm.prepare(self.manager, self.progress)
        whole.read.assert_not_called()
        self.assertEqual(self.conn.request.call_count, 1)
        call = self.conn.request.call_args
        self.assertEqual(call.args, ("GET", "/Zhop0rez/BetterPlayerModel/releases/download/v1.1.6/" + bpm.SOURCE_NAME))
        self.assertEqual(call.kwargs["headers"]["Range"], "bytes=0-13808890")
        self.assertFalse(self.cached.exists())

    def test_download_redirect_cache_and_original_priority(self):
        self.mini_jar()
        redir = Reply(b"", 0, 0, 302, Location="https://release-assets.githubusercontent.com/file")
        self.conn.getresponse.side_effect = [redir, *self.replies]
        self.assertEqual(bpm.prepare(self.manager, self.progress), self.cached)
        self.assertEqual(self.cached.read_bytes(), self.minimal)
        expected = [f"bytes={a}-{b-1}" for a, b, _ in bpm._RANGES]
        self.assertEqual([x.kwargs["headers"]["Range"] for x in self.conn.request.call_args_list],
                         [expected[0], *expected])
        self.https.reset_mock()
        self.assertEqual(bpm.prepare(self.manager, None), self.cached)
        self.original.write_bytes(self.full)
        for progress in (None, self.progress):
            self.assertEqual(bpm.prepare(self.manager, progress), self.original)
        self.assertEqual(self.original.read_bytes(), self.full)
        self.assertEqual(self.cached.read_bytes(), self.minimal)
        self.https.assert_not_called()

    def test_no_download_on_revalidation_or_invalid_local_jar(self):
        self.mini_jar()
        with self.assertRaisesRegex(ValueError, "vestiaire"):
            bpm.prepare(self.manager, None)
        self.assertFalse(self.cached.parent.exists())
        self.original.write_bytes(b"X" + self.full[1:])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            bpm.prepare(self.manager, self.progress)
        self.original.unlink()
        self.original.symlink_to(self.cached)
        with self.assertRaises(ValueError):
            bpm.prepare(self.manager, self.progress)
        self.https.assert_not_called()

    def test_damaged_download_and_wrong_output_never_replace_cache(self):
        self.mini_jar()
        self.cached.parent.mkdir(parents=True)
        self.cached.write_bytes(b"X" + self.minimal[1:])
        with self.assertRaises(ValueError):
            bpm.prepare(self.manager, None)
        self.https.assert_not_called()
        self.replies[-1].write(b"!")  # Réponse de même taille, contenu différent.
        self.replies[-1].seek(0)
        with self.assertRaisesRegex(ValueError, "partiel"):
            bpm.prepare(self.manager, self.progress)
        self.mini_jar()
        with patch.object(bpm, "SHA256", "0" * 64), self.assertRaisesRegex(ValueError, "Empreinte"):
            bpm.prepare(self.manager, self.progress)
        self.assertEqual(self.cached.read_bytes(), b"X" + self.minimal[1:])
        self.assertEqual(list(self.cached.parent.iterdir()), [self.cached])

    def test_symlinked_cache_and_url_in_exception(self):
        self.conn.getresponse.side_effect = TimeoutError("url-signee")
        with self.assertRaises(ValueError) as err:
            bpm.prepare(self.manager, self.progress)
        self.assertNotIn("url-signee", str(err.exception))
        self.cached.symlink_to(self.original)
        self.https.reset_mock()
        with self.assertRaises(ValueError):
            bpm.prepare(self.manager, self.progress)
        self.https.assert_not_called()
