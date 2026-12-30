"""Simulations HTTPS et cache temporaire, sans accès réseau."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch

import telechargements_jeu as jeu


URL = "https://maven.fabricmc.net/net/fabricmc/exemple.jar"
BODY = b"contenu de test"
SHA1 = hashlib.sha1(BODY).hexdigest()
SHA256 = hashlib.sha256(BODY).hexdigest()


class Response(BytesIO):
    def __init__(self, data=BODY, status=200, length=len(BODY)):
        super().__init__(data)
        self.status = status
        self.length = None if length is None else str(length)

    def getheader(self, name):
        return self.length if name == "Content-Length" else None


class Downloads(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "shared"
        self.path = self.root / "libraries/net/fabricmc/exemple.jar"
        self.cancel = threading.Event()
        self.cache = jeu.Cache(self.root, self.cancel)
        self.addCleanup(self.cache.close)
        self.https = self.enterContext(patch.object(jeu, "HTTPSConnection"))
        self.http = self.https.return_value
        self.http.getresponse.side_effect = Response
        self.pause = self.enterContext(patch.object(self.cancel, "wait"))

    def test_reuse_verified_files_and_connections(self):
        self.assertEqual(self.cache.ensure(self.path, URL, SHA1, len(BODY)), self.path)
        self.assertEqual(self.path.read_bytes(), BODY)
        self.cache.ensure(self.path, URL, sha256=SHA256.upper())
        self.http.request.assert_called_once_with("GET", "/net/fabricmc/exemple.jar",
                                                  headers={"User-Agent": "Minecraft-Couchcraft-Batocera"})
        self.path.write_bytes(BODY[::-1])
        self.cache.ensure(self.path, URL, SHA1, sha256=SHA256)
        self.assertEqual(self.path.read_bytes(), BODY)
        self.assertEqual(self.cache.read(URL), BODY)
        self.assertEqual(self.http.request.call_count, 3)
        self.https.assert_called_once_with("maven.fabricmc.net", timeout=12)
        self.cache.close()
        self.http.close.assert_called_once()

    def test_refuse_untrusted_urls_and_invalid_metadata(self):
        for url in ("http://maven.fabricmc.net/a", "https://user@maven.fabricmc.net/a", URL+"?private",
                    URL+"#private", URL+"\n", "https://maven.fabricmc.net.evil.example/a",
                    "https://other.invalid/private", "https://maven.fabricmc.net:8080/a"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.cache.read(url)
        for kwargs in ({}, {"sha1": "a"}, {"sha1": SHA1, "sha256": "z"*64},
                       {"sha1": SHA1, "size": -1}, {"sha1": SHA1, "size": True},
                       {"sha1": SHA1, "size": 20, "limit": 10}):
            with self.assertRaises(ValueError):
                self.cache.ensure(self.path, URL, **kwargs)
        self.https.assert_not_called()

    def test_commit_only_after_full_verification_and_no_redirects(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(b"ancien")
        for reply in (Response(BODY[::-1]), Response(status=302), Response(status=404),
                      Response(length=100), Response(length="bad"), Response(BODY+b"x", length=None)):
            self.http.getresponse.side_effect = [reply]
            with self.assertRaises(ValueError):
                self.cache.ensure(self.path, URL, SHA1, len(BODY))
            self.assertEqual(self.path.read_bytes(), b"ancien")
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        self.pause.assert_not_called()
        for length in (len(BODY), None):
            self.http.getresponse.side_effect = [Response(length=length)]
            with self.assertRaises(ValueError):
                self.cache.read(URL, limit=len(BODY)-1)

    def test_bounded_retries_after_incomplete_download(self):
        self.http.getresponse.side_effect = [Response(b"xxx"), Response(status=503), Response()]
        self.cache.ensure(self.path, URL, sha256=SHA256)
        self.assertEqual(self.path.read_bytes(), BODY)
        self.assertEqual(self.pause.call_count, 2)
        self.http.getresponse.side_effect = TimeoutError("private")
        with self.assertRaises(ValueError) as caught:
            self.cache.read(URL)
        self.assertNotIn("private", str(caught.exception))
        self.assertEqual(self.http.getresponse.call_count, 6)

    def test_cancel_during_read_preserves_previous_file(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(b"ancien")
        self.http.getresponse.side_effect = lambda: self.cancel.set() or Response()
        with self.assertRaises(InterruptedError):
            self.cache.ensure(self.path, URL, SHA1)
        self.assertEqual(self.path.read_bytes(), b"ancien")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        with self.assertRaises(InterruptedError):
            self.cache.read(URL)
        self.http.request.assert_called_once()

    def test_parent_escape_and_symlinks_refused_before_network(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        (self.root / "alias").symlink_to(outside)
        (self.root / "bad").symlink_to(outside / "missing")
        for path in (self.root, Path("relative"), self.root / "../outside/file", outside / "file",
                     self.root / "alias/file", self.root / "bad"):
            with self.subTest(path=path), self.assertRaises((ValueError, OSError)):
                self.cache.ensure(path, URL, SHA1)
        with self.assertRaises(ValueError):
            jeu.Cache(self.root / "alias")
        self.assertEqual(list(outside.iterdir()), [])
        self.https.assert_not_called()

    def test_parallel_downloads_to_common_parent(self):
        paths = [self.path.with_name(f"item-{n}") for n in range(24)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            result = list(pool.map(lambda p: self.cache.ensure(p, URL, SHA1), paths))
        self.assertEqual(result, paths)
        self.assertEqual(set(self.path.parent.iterdir()), set(paths))
        self.assertTrue(all(path.read_bytes() == BODY for path in paths))
