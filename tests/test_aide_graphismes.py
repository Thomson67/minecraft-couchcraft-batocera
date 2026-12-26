"""L’aide doit suivre la valeur affichée, même avant d'appliquer les réglages."""
import unittest

from aide_graphismes import explication
import graphismes
from langues import LANGUAGES
import rendu_options


class AideGraphismes(unittest.TestCase):
    def test_tous_les_choix_et_toutes_les_langues(self):
        for champ, choix in graphismes.choices("classic").items():
            textes = set()
            for valeur, _ in choix:
                valeurs = dict(graphismes.defaults("classic"), **{champ: valeur})
                for code in LANGUAGES:
                    with self.subTest(champ=champ, valeur=valeur, code=code):
                        texte = explication(champ, valeurs, code)
                        self.assertTrue(texte.strip())
                        self.assertNotIn(texte, textes)
                        self.assertLessEqual(len(texte), 200)
                        textes.add(texte)

    def test_profils_complementary_et_qualite_inactive(self):
        for qualite, _ in graphismes.choices("classic")["quality"]:
            valeurs = dict(graphismes.defaults("classic"), engine="omega", shader="reimagined", quality=qualite)
            profil = rendu_options.options(valeurs)[2]
            distance = next(ligne.split("=")[1] for ligne in profil.splitlines() if ligne.startswith("shadowDistance="))
            for code in LANGUAGES:
                actif = explication("quality", valeurs, code)
                self.assertIn(str(int(float(distance))), actif)
                inactif = explication("quality", dict(valeurs, shader="off"), code)
                self.assertNotEqual(actif, inactif)
                self.assertLessEqual(len(inactif), 200)

    def test_portee_des_chunks_et_exceptions(self):
        for code in LANGUAGES:
            for distance, _ in graphismes.choices("classic")["distance"]:
                if distance.isdigit():
                    texte = explication("distance", {"distance": distance}, code)
                    self.assertIn(str(16 * int(distance)), texte)
            for valeur, _ in graphismes.choices("classic")["texture"]:
                texte = explication("texture", {"texture": valeur}, code)
                for carte in ("Anaglyph", "Tales of Silta", "Rule Zero", "City of the Dead"):
                    self.assertIn(carte, texte)

    def test_repli_vers_le_francais_ou_le_texte_du_menu(self):
        valeurs = graphismes.defaults("classic")
        self.assertEqual(explication("engine", valeurs), explication("engine", valeurs, "inconnu"))
        self.assertEqual(explication("direct", valeurs), "")
        self.assertEqual(explication("texture", {"texture": "inconnue"}), "")
