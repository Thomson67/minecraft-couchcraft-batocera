"""Une sélection de mods de survie correspond toujours au même dossier de jeu."""
from itertools import combinations


# L'ordre et les identifiants de sauvegarde sont indépendants des intitulés affichés.
MODS = {
    "ferme": ("Ferme", "Cuisine et potager", "Farmer’s Delight", "Cultive des légumes et prépare des repas. Commence ici pour une partie tranquille."),
    "dungeons": ("Donjons", "Donjons et tavernes", "Dungeons and Taverns", "Cherche une taverne puis échange avec son cartographe. Certaines expéditions demandent de combattre."),
    "terralith": ("Biomes", "Nouveaux paysages", "Terralith", "Découvre de nouvelles montagnes et des biomes inédits en explorant le terrain."),
    "bacap": ("Défis", "Objectifs à réaliser", "BlazeandCave’s Advancements", "Ouvre Progrès dans le jeu pour choisir des défis. Les objectifs sont en anglais."),
}
COMBINATIONS = {"survie-" + "-".join(parts): parts
                for n in range(2, len(MODS) + 1) for parts in combinations(MODS, n)}


def key_for(choices):
    selected = set(choices)
    if not selected or not selected <= MODS.keys():
        raise ValueError("Choisis au moins une activité.")
    if len(selected) == 1:
        return next(iter(selected))  # Réutiliser la fiche et les mondes du mod seul.
    return next(key for key, parts in COMBINATIONS.items() if set(parts) == selected)


def title(parts):
    return " + ".join(MODS[part][0] for part in MODS if part in parts)


class Selection:
    """Le jeu ne reçoit les choix qu'après validation explicite."""
    def __init__(self):
        self.selected = {"ferme", "dungeons"}
        self.index = 0

    @property
    def field(self):
        return tuple(MODS)[self.index] if self.index < len(MODS) else None

    def command(self, key):
        if key == "exit":
            return "exit"
        if key == "back":
            return "return"
        if key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % (len(MODS) + 1)
        elif key == "play" or (key == "activate" and self.field is None):
            return "apply" if self.selected else "empty"
        elif key in ("activate", "left", "right") and self.field:
            self.selected.symmetric_difference_update([self.field])
