"""Le serveur ne doit jamais être sollicité pour la zone exclue, même en cas d'erreur."""
import hashlib
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import catalogue
import packs_visuels as pv


class Response(BytesIO):
    def __init__(self, data, bounds, tag):
        super().__init__(data)
        self.status = 206
        self.headers = {"ETag": tag, "Content-Range": bounds}
        self.read_count = 0

    def read(self, n=-1):
        self.read_count += 1
        return super().read(n)


class VisualTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.target = Path(work.name) / "visual.zip"
        data = BytesIO()
        with ZipFile(data, "w") as z:
            z.writestr("pack.mcmeta", b"{}")
            z.writestr("assets/test/sounds.json", b"{}")
            z.writestr("assets/test/sounds/music/skip.txt", b"excluded")
            z.writestr("assets/test/textures/test.png", b"image")
            self.first, self.last = (i.header_offset for i in z.infolist()[-2:])
        raw = data.getvalue()
        a, b = raw[:self.first], raw[self.last:]
        self.tag = "version-test"
        self.spec = {"project": "test", "version_id": "release", "kind": "resources",
                     "file": "Test pack.zip", "size": len(raw), "visual": {
                         "etag": self.tag, "prefix_end": len(a), "suffix_start": self.last,
                         "prefix_sha256": hashlib.sha256(a).hexdigest(),
                         "suffix_sha256": hashlib.sha256(b).hexdigest()}}
        self.responses = [Response(chunk, f"bytes {start}-{start+len(chunk)-1}/{len(raw)}", '"version-test"')
                          for chunk, start in ((a, 0), (b, self.last))]
        fake = patch("packs_visuels.build_opener")
        self.network = fake.start().return_value.open
        self.addCleanup(fake.stop)
        self.network.side_effect = self.responses

    def test_selective_install(self):
        pv.fetch_visual(self.spec, self.target)
        self.assertEqual(self.network.call_count, 2)
        for call, resp in zip(self.network.call_args_list, self.responses):
            req = call.args[0]
            self.assertEqual(req.full_url, "https://cdn.modrinth.com/data/test/versions/release/Test%20pack.zip")
            self.assertEqual(req.get_header("Range"), "bytes=" + resp.headers["Content-Range"].split("/")[0][6:])
            self.assertEqual(req.get_header("If-match"), '"version-test"')
            self.assertEqual(req.get_header("Accept-encoding"), "identity")
        with ZipFile(self.target) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.namelist(), ["pack.mcmeta", "assets/test/textures/test.png"])
            self.assertEqual(z.read(z.namelist()[1]), b"image")

    def test_rejects_full_response_before_read(self):
        self.responses[0].status = 200
        with self.assertRaisesRegex(ValueError, "portion"):
            pv.fetch_visual(self.spec, self.target)
        self.assertEqual(self.responses[0].read_count, 0)
        self.network.assert_called_once()
        self.assertFalse(self.target.exists())

    def test_bad_range_tag_or_encoding_never_read(self):
        for h, val in (("ETag", '"other"'), ("Content-Range", "bytes 0-1/4"), ("Content-Encoding", "gzip")):
            with self.subTest(header=h):
                res = Response(b"abc", "bytes 0-2/3", '"version-test"')
                res.headers[h] = val
                self.network.side_effect = [res]
                with self.assertRaisesRegex(ValueError, "portion"):
                    pv.read_part(SimpleNamespace(open=self.network), "https://example.org/", '"version-test"', 3, 0, 3, "", BytesIO())
                self.assertEqual(res.read_count, 0)

    def test_bad_checksum_or_truncation(self):
        self.spec["visual"]["suffix_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "changé"):
            pv.fetch_visual(self.spec, self.target)
        self.assertFalse(self.target.exists())
        self.network.side_effect = [Response(b"x", "bytes 0-1/3", '"test"')]
        with self.assertRaisesRegex(ValueError, "incomplet"):
            pv.read_part(SimpleNamespace(open=self.network), "https://example.org/", '"test"', 3, 0, 2, "", BytesIO())

    def test_no_full_download_or_invalid_spans(self):
        with patch("catalogue.subprocess.run") as run:
            for spec in (self.spec, {"local": True}):
                with self.assertRaises(ValueError):
                    catalogue.fetch(spec, self.target)
            run.assert_not_called()
        for start in (0, self.last, self.last + 2):
            self.spec["visual"]["prefix_end"] = start
            with self.assertRaises(ValueError):
                pv.fetch_visual(self.spec, self.target)
        self.network.assert_not_called()

    def test_assembly_rejects_foreign_paths_and_code(self):
        for name in ("../file.png", "assets/../../a.png", "assets/a.class", "/a.png"):
            data = BytesIO()
            with ZipFile(data, "w") as z:
                z.writestr("pack.mcmeta", b"{}")
                z.writestr(name, b"example")
            with self.assertRaisesRegex(ValueError, "inattendu"):
                pv.assemble(data, BytesIO())
