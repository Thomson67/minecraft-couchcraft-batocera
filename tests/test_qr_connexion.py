"""Vérification hors ligne des symboles de connexion Microsoft."""
import hashlib
import unittest

from qr_connexion import matrix


# Symboles relus par ZXing-C++ 3.2.2 en 3, 6, 9 et 12 pixels par module.
# Le lecteur externe n'est requis ni sur Batocera ni pour les tests courants.
SYMBOLS = {
    "https://www.microsoft.com/link":
        "501119882b5897355f93e60ebd306450727cfcec846d362553521faec27e6fcf",
    "https://microsoft.com/devicelogin":
        "3f1013a2b6331330749e4bd7bf0de2bb1e6707f24bcd443fab34d79169d91e43",
    "https://www.microsoft.com/devicelogin":
        "9593aed2cf5df5b23350417f447814421d7750888329a7d7f017c87817e68824",
}


class QRConnexion(unittest.TestCase):
    def test_scanned_symbols_and_quiet_zone(self):
        for url, fingerprint in SYMBOLS.items():
            with self.subTest(url=url):
                rows = matrix(url)
                self.assertEqual(len(rows), 37)
                for y, row in enumerate(rows):
                    self.assertEqual(len(row), 37)
                    self.assertTrue(all(type(bit) is bool for bit in row))
                    self.assertFalse(any(row if y < 4 or y >= 33 else row[:4] + row[-4:]))
                self.assertTrue(rows[4][4])
                pixels = b"".join(bytes(row) for row in rows)
                self.assertEqual(hashlib.sha256(pixels).hexdigest(), fingerprint)

    def test_no_secret_or_unexpected_url(self):
        for value in (None, "", "http://www.microsoft.com/link", "https://www.microsoft.com.evil.example/link",
                      "https://www.microsoft.com/link?code=secret", "https://microsoft.com/devicelogin#secret",
                      "https://www.microsoft.com/link\nsecret"):
            with self.assertRaises(ValueError) as error:
                matrix(value)
            self.assertNotIn("secret", str(error.exception))
