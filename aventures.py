"""Deux mini-campagnes originales en français pour Minecraft Java 26.3."""

import json
from pathlib import Path
from typing import NamedTuple
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


class Etape(NamedTuple):
    titre: str
    objectif: str
    icone: str
    suite: str
    bloc: str = ""  # Si renseigné, valider la pose de ce bloc au lieu de sa collecte.


class Aventure(NamedTuple):
    titre: str
    intro: str
    etapes: tuple[Etape, ...]


AVENTURES = {
    "phare": Aventure(
        "Le phare de Brume",
        "La tempête a éteint le phare. Guide la barque de Maëlle jusqu’au port.",
        (
            Etape("L’atelier du cap", "Récupère un établi en assemblant quatre planches.",
                  "crafting_table", "Dans le tiroir, un croquis montre la vitre brisée du phare."),
            Etape("Les braises", "Récupère un four. Dispose huit pierres autour d’une case vide.",
                  "furnace", "Il reste du sable dans tes bottes. Et si on refaisait la vitre ?"),
            Etape("La vitre du phare", "Récupère du verre en faisant cuire du sable.",
                  "glass", "Dans le reflet, une voile déchirée ! Il manque la monture de la lampe."),
            Etape("Du fer pour la lampe", "Récupère un lingot de fer. Fais fondre du fer brut dans le four.",
                  "iron_ingot", "Maëlle frappe trois coups sur la coque. C’est le signal convenu."),
            Etape("Une étoile de poche", "Récupère une lanterne. Entoure une torche de huit pépites de fer.",
                  "lantern", "La barque dérive vers les récifs. Fais vite !"),
            Etape("Retour au port", "Pose la lanterne. Choisis un endroit que Maëlle verrait de loin.",
                  "lantern", "Trois coups en réponse ! Maëlle a trouvé la passe. La barque est à quai.",
                  bloc="lantern"),
        ),
    ),
    "moisson": Aventure(
        "La fête du moulin",
        "La crue a emporté la farine la veille de la fête. Sauve le banquet du village.",
        (
            Etape("Les rescapées", "Récupère des graines de blé en cassant de l’herbe.",
                  "wheat_seeds", "Quelques graines ont résisté. Le pré près du ruisseau est libre."),
            Etape("Le pré du meunier", "Récupère une houe en pierre. Assemble deux pierres et deux bâtons.",
                  "stone_hoe", "Le meunier te confie sa parcelle. Laisse de la place pour six épis."),
            Etape("Les semailles", "Laboure un bloc de terre près de l’eau et sème du blé.",
                  "wheat_seeds", "Les enfants guettent les premières pousses. Attends que les épis dorent.",
                  bloc="wheat"),
            Etape("L’or des champs", "Récupère du blé mûr. Garde trois blés pour le dessert.",
                  "wheat", "Le moulin tourne de nouveau. On sent déjà la chaleur du fournil."),
            Etape("La première miche", "Récupère du pain en alignant trois blés sur l’établi.",
                  "bread", "Le meunier retrouve la recette du gâteau. C’est à toi de le servir !"),
            Etape("À table !", "Pose un gâteau. Il faut trois seaux de lait, deux sucres, un œuf et trois blés.",
                  "cake", "Le banquet est sauvé. Le meunier garde la première part pour toi.",
                  bloc="cake"),
        ),
    ),
}


def campaigns() -> list[dict]:
    return [
        {
            "id": identifier,
            "title": story.titre,
            "description": story.intro,
            "hint": f"{len(story.etapes)} étapes par joueur. {story.etapes[0].objectif} "
                    "Consulte le menu Progrès pour la suite.",
        }
        for identifier, story in AVENTURES.items()
    ]


def _criterion(step, parent):
    # En 26.3, player attend une condition unique. Le lien parent seul ne
    # garantit que l'affichage en arbre, pas l'ordre de validation des étapes.
    conditions = {
        "player": {
            "type": "minecraft:entity_properties",
            "entity": "this",
            "predicate": {"minecraft:type_specific/player": {"advancements": {parent: True}}},
        }
    }
    if step.bloc:
        conditions["location"] = {"type": "minecraft:match_block", "blocks": "minecraft:" + step.bloc}
        return {"trigger": "minecraft:placed_block", "conditions": conditions}
    conditions["items"] = [{"items": "minecraft:" + step.icone}]
    return {"trigger": "minecraft:inventory_changed", "conditions": conditions}


def _message(text, color):
    return "tellraw @s " + json.dumps({"text": text, "color": color}, ensure_ascii=False) + "\n"


def _write(pack, path, value):
    # Date et permissions constantes pour conserver la même empreinte à chaque installation.
    member = ZipInfo(path)
    member.external_attr = 0o100644 << 16
    if isinstance(value, dict):
        value = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    pack.writestr(member, value.encode("utf-8"), compress_type=ZIP_DEFLATED)


def build(identifier: str, dest: Path):
    """Génère un datapack sans dépendance, sans écriture dans les mondes."""
    if identifier not in AVENTURES:
        raise ValueError(f"Aventure inconnue « {identifier} ».")
    story = AVENTURES[identifier]
    namespace = "batocera_" + identifier
    count = len(story.etapes)
    with ZipFile(dest, "w") as pack:
        _write(pack, "pack.mcmeta", {"pack": {
            "description": story.titre, "min_format": [121, 0], "max_format": [121, 0],
        }})
        # Le premier tick ouvre le journal une fois, y compris pour un joueur
        # qui rejoint plus tard. Il n'y a pas de fonction exécutée en boucle.
        for index, step in enumerate((None, *story.etapes)):
            name = f"etape_{index}"
            parent = f"{namespace}:etape_{index - 1}"
            display = {
                "icon": {"id": "minecraft:" + (step.icone if step else "book")},
                "title": {"text": step.titre if step else story.titre},
                "description": {"text": step.objectif if step else story.intro},
                "announce_to_chat": False,
                "frame": "challenge" if index == count else "task",
            }
            advancement = {
                "display": display,
                "criteria": {"objectif": _criterion(step, parent) if step else {"trigger": "minecraft:tick"}},
                "rewards": {"function": f"{namespace}:{name}"},
            }
            if step:
                advancement["parent"] = parent
                xp = 50 if index == count else 5 * (index + 1)
                advancement["rewards"]["experience"] = xp
                message = _message(f"{step.titre} · +{xp} XP", "gold") + _message(step.suite, "white")
            else:
                display["background"] = "minecraft:gui/advancements/backgrounds/stone"
                message = _message(story.titre, "gold") + _message(story.intro, "white")
                message += _message("Tu as déjà l’objet demandé ? Dépose-le dans un coffre puis reprends-le.", "gray")
            if index < count:
                message += _message(f"{index + 1}/{count} · {story.etapes[index].objectif}", "aqua")
            else:
                message += _message("Aventure terminée !", "green")
            _write(pack, f"data/{namespace}/advancement/{name}.json", advancement)
            _write(pack, f"data/{namespace}/function/{name}.mcfunction", message)
