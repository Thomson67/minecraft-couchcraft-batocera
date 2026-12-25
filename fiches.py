"""Indications de jeu du catalogue, distinctes des essais sur le matériel."""
from dataclasses import dataclass

import narrations


@dataclass(frozen=True)
class Fiche:
    duree: str
    langues: str
    difficulte: str
    famille: str
    reseau: str = "Prévu"
    minimum: int = 1
    maximum: int = 4
    ecran: str = "À confirmer"
    recit: bool = False
    preuve: str = "Aucune limite de groupe repérée. Essai sur Batocera à effectuer."
    validation: str = "À vérifier en jeu sur Batocera"

    @property
    def joueurs(self):
        if self.minimum == self.maximum:
            return f"{self.minimum} joueurs requis"
        return f"{self.minimum} à {self.maximum} joueurs"

    def lignes(self):
        return [
            ("Joueurs", self.joueurs),
            ("Écran partagé", self.ecran),
            ("LAN", self.reseau),
            ("Durée", self.duree),
            ("Langues", self.langues),
            ("Difficulté", self.difficulte),
            ("En famille", self.famille),
        ]


# Nombre de joueurs locaux visé sur un seul écran. Le filtre ne change pas le jeu.
FICHES = {
    "classic": Fiche("Libre", "Langue du jeu", "Au choix", "Oui en paisible",
                     "Hôte pris en charge", ecran="Testé par l’auteur", validation="Couchcraft classique · 4 vues testées par l’auteur sous OpenGL",
                     preuve="Omega et les shaders restent à essayer sur ta machine. Les mods du profil classique peuvent changer le résultat."),
    "anaglyph": Fiche("30 à 45 min", "EN, ES, KO", "Intermédiaire", "Oui avec aide",
                      "À deux", 2, 2, recit=True, validation="Carte prévue pour deux rôles distincts",
                      preuve="La carte distribue deux rôles distincts. La vue de l’autre joueur peut révéler des indices."),
    "last-adventure": Fiche("Non précisée", "EN", "Soutenue", "Avec aide · combats",
                            "Prévu par l’auteur", recit=True, validation="Coop prévue · Le groupe avance ensemble",
                            preuve="Le code adapte le combat au groupe, y compris à quatre. Tous doivent finir chaque épreuve."),
    "phare": Fiche("≈ 20 à 40 min", "FR", "Facile", "Oui", "Prévu", recit=True,
                   validation="Chargement vérifié en 26.3 · Progression individuelle",
                   preuve="Six objectifs par personne. Progression individuelle dans le même monde."),
    "moisson": Fiche("≈ 35 à 75 min", "FR", "Facile", "Oui", "Prévu", recit=True,
                     validation="Chargement vérifié en 26.3 · Progression individuelle",
                     preuve="Six objectifs par personne. Les récoltes se partagent, la validation reste individuelle."),
    "town": Fiche("Plusieurs sessions", "EN", "Intermédiaire", "Avec aide · attaques",
                  "Coop prévue", recit=True, validation="Chargement vérifié en 26.3 · Coop prévue par l’auteur",
                  preuve="L’auteur prévoit une colonie commune ou une par joueur. Aucun plafond précisé pour la coop."),
    "rulezero": Fiche("20 à 30 min", "Voix et textes EN", "Intermédiaire", "Attention aux flashs",
                      "Pack sur chaque PC", recit=True, validation="1 à 8 annoncés par l’auteur · 4 maximum sur un écran",
                      preuve="L’auteur prévoit 1 à 8 joueurs. Couchcraft en affiche au plus 4. Effets de caméra et vue inversée à tester."),
    "city": Fiche("Non précisée", "EN · à confirmer", "Difficile", "Zombies · public averti",
                  "Coop prévue", recit=True, validation="Téléchargement et monde 26.3 vérifiés",
                  preuve="Carte classée coop à quatre pour Java 26.3. Les commandes et les vues en split restent à vérifier."),
    "bacap": Fiche("Plusieurs sessions", "EN", "Progressive", "Avec aide · lecture",
                   "Multi prévu", preuve="Le pack accepte le multijoueur. La progression dépend des réglages du monde."),
    "recipes": Fiche("Plusieurs sessions", "EN", "Progressive", "Avec aide · lecture",
                     "À confirmer", preuve="Les recettes dépendent des progrès de chacun. Tester le déblocage pour les invités avant une longue partie."),
    "dungeons": Fiche("Libre", "FR et EN inclus", "Soutenue", "Avec aide · combats"),
    "qraftyfied": Fiche("Libre", "Jeu · peu de texte", "Variable", "Oui avec aide", "Multi prévu"),
    "terralith": Fiche("Libre", "FR et EN inclus", "Au choix", "Oui en paisible"),
    "nether": Fiche("Libre", "FR et EN inclus", "Difficile", "Avec aide · créatures", "Mêmes mods requis"),
    "ferme": Fiche("Libre", "FR et EN inclus", "Facile", "Oui", "Mêmes mods requis"),
    "end": Fiche("Libre", "EN, DE, ES et autres", "Difficile", "Avec aide · combats", "Mêmes mods requis"),
    "silta": Fiche("Plusieurs sessions", "EN, ES, IT et autres", "Soutenue", "Avec aide · combats",
                   "Multi prévu", preuve="L’auteur annonce la coop. Les sorts et interfaces doivent encore être essayés en écran partagé."),
    "skins": Fiche("Libre", "Langue du jeu", "Inchangée", "Selon les skins", "Local sur chaque PC",
                   preuve="Deux tenues de départ alternent pour quatre pseudos. Tu peux remplacer le PNG de chaque joueur."),
    "faithful": Fiche("Libre", "Langue du jeu", "Inchangée", "Selon le monde", "Local sur chaque PC"),
    "staytrue": Fiche("Libre", "Langue du jeu", "Inchangée", "Selon le monde", "Local sur chaque PC",
                      validation="Pack reconnu par Minecraft 26.3 · Écran partagé à tester",
                      preuve="Les textures de base se chargent sans Iris. Les effets de textures connectées restent à vérifier."),
    "mario": Fiche("Libre", "Jeu et éléments EN", "Inchangée", "Oui en paisible", "Local sur chaque PC",
                   preuve="Pack visuel commun aux quatre vues. Interface et rendu à vérifier en écran partagé."),
}
for story in narrations.campaigns():
    FICHES[story["id"]] = Fiche(
        story["duration"], "FR", story["difficulty"], story["family"], "4 au total", 4, 4,
        recit=True, validation="Chargement vérifié en 26.3 · Progression collective",
        preuve="La progression demande quatre joueurs actifs dans le même monde. Le récit attend si un joueur quitte la partie.")


def survie_card(parts):
    return Fiche("Libre", "Défis en anglais" if "bacap" in parts else "Langue du jeu",
                 "Au choix", "Oui en paisible", "Même sélection",
                 validation="Garde Minecraft 26.3 et Fabric dans CLauncher.",
                 preuve="Chaque sélection de mods retrouve ses propres mondes. Le jeu en écran partagé reste à tester.")


FILTRES = {"all": "Tous", "1": "Solo", "2": "2 joueurs", "3": "3 joueurs", "4": "4 joueurs",
           "stories": "Campagnes à 4", "imports": "Imports"}


def filter_cards(entries, mode):
    if mode == "imports":
        return [r for r in entries if r["id"] in {"rulezero", "end"}]
    if mode == "all":
        return [r for r in entries if r["status"] not in ("waiting", "blocked")]
    players = 4 if mode == "stories" else int(mode)
    result = []
    for row in entries:
        card = row.get("fiche") or FICHES.get(row["id"])
        if (row["status"] not in ("waiting", "blocked") and card and card.minimum <= players <= card.maximum
                and (mode != "stories" or card.recit)):
            result.append(row)
    return result
