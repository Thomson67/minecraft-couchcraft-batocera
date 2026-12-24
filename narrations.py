"""Deux aventures à quatre. Le monde conserve le chapitre, sans réserver les rôles."""

import json
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile

from aventures import _write


class Chapter(NamedTuple):
    title: str
    story: str
    goal: str
    help: str
    items: tuple[str, str, str, str]
    ground: tuple[str, ...] = ()
    location: str = ""


class Story(NamedTuple):
    title: str
    intro: str
    difficulty: str
    family: str
    duration: str
    chapters: tuple[Chapter, ...]
    ending: str


TOOLS = ("stone_axe", "stone_pickaxe", "stone_shovel", "stone_hoe")
GEAR = ("compass", "water_bucket", "lantern", "iron_pickaxe")
INK = ("glass", "glass_bottle", "charcoal", "torch")
PARTS = ("stone_button", "tripwire_hook", "lever", "stone_pressure_plate")
STATIONS = ("crafting_table", "furnace", "cobblestone", "sand")
CIRCLE = "Rassemblez-vous dans un rayon de quatre blocs. Chacun tient sa pièce en main principale."
ACTIVE = "@a[gamemode=!spectator]"


STORIES = {
    "minuit": Story(
        "Les lettres de minuit",
        "Chaque nuit, Léonie reçoit une lettre sans encre. À quatre, déchiffrez les indices de la poste abandonnée.",
        "Facile", "Oui · lecture et déduction", "25 à 50 min · estimation",
        (
            Chapter(
                "Les quatre empreintes",
                "La poste a fermé il y a vingt ans. Ce matin, Léonie a trouvé quatre empreintes dans le papier de sa lettre.",
                "Montrez un bâton, un bloc de sable, un bloc de pierres et une pelle en bois.",
                "Mine de la roche avec une pioche en bois pour obtenir le bloc de pierres.",
                ("stick", "sand", "cobblestone", "wooden_shovel"),
            ),
            Chapter(
                "Le comptoir du tri",
                "Les empreintes forment le plan du vieux comptoir. Quatre manivelles en bois manquent à l’appel.",
                "Un bâton par personne. Montez chacun sur un bloc différent parmi établi, four, pierres et sable.",
                "Posez les quatre blocs côte à côte. Tenez-vous au centre de chaque bloc avec un bâton à la main.",
                ("stick",) * 4, STATIONS,
            ),
            Chapter(
                "Le laboratoire",
                "Le double fond du comptoir révèle une recette. À la lueur d’une flamme, l’encre de Léonie réapparaîtra.",
                "Réunissez un bloc de verre, une fiole vide, du charbon de bois et une torche. Gardez le comptoir.",
                "Fais cuire quatre sables puis assemble trois verres en V. Fais cuire une bûche pour le charbon de bois.",
                INK,
            ),
            Chapter(
                "Le code du postier",
                "Des lettres se dessinent. Le verre retrouve le sable. La fiole attend sur l’établi. Le charbon de bois fuit le four.",
                "Gardez les quatre objets du laboratoire. Sur le comptoir, associez chaque objet à un bloc en suivant le code.",
                "Verre sur sable, fiole vide sur établi, charbon de bois sur pierres et torche sur four.",
                INK, ("sand", "crafting_table", "cobblestone", "furnace"),
            ),
            Chapter(
                "Une initiale à l’envers",
                "Un L à l’envers ! Léonie écrivait comme ça à six ans. La dernière page est coincée dans le mécanisme de tri.",
                "Fabriquez un bouton en pierre, un crochet, un levier et une plaque de pression en pierre.",
                "Cuis des blocs de pierres pour le bouton et la plaque. Pour le crochet, aligne fer, bâton et planche en colonne.",
                PARTS,
            ),
            Chapter(
                "Le dernier casier",
                "Une consigne sous le volet. Le bouton va sur le sable. Le crochet reste sur les pierres. Le levier évite l’établi.",
                "Reprenez vos places sur les quatre blocs avec les pièces du mécanisme à la main.",
                "Bouton sur sable, crochet sur pierres, levier sur four et plaque de pression sur établi.",
                PARTS, ("sand", "cobblestone", "furnace", "crafting_table"),
            ),
        ),
        "La machine rend sa lettre à Léonie. « Chère moi du futur, as-tu encore le temps de jouer ? » "
        "Elle rit et glisse quatre invitations dans la fente. À minuit, vos boîtes aux lettres claquent ensemble.",
    ),
    "boussole": Story(
        "La boussole des brumes",
        "La rivière qui remonte la montagne a disparu des cartes. Suivez sa trace de la rive aux galeries, puis jusqu’au sommet.",
        "Intermédiaire", "Avec aide · grottes et hauteurs", "45 à 90 min · estimation",
        (
            Chapter(
                "La carte de Nori",
                "Nori, cartographe, vous confie un plan détrempé. Sa rivière coule vers le sommet. Erreur de dessin ou piste oubliée ?",
                "Répartissez quatre outils en pierre. Il faut une hache, une pioche, une pelle et une houe.",
                "Préparez neuf blocs de pierres et huit bâtons. Gardez les quatre outils pour la traversée.",
                TOOLS,
            ),
            Chapter(
                "Le gué",
                "Dans vos mains, les manches vibrent à l’approche d’une rive. La carte ne se lit que les pieds dans l’eau.",
                "Gardez chacun votre outil en pierre. Entrez tous les quatre dans l’eau peu profonde.",
                "Tenez-vous dans un bloc d’eau libre, tête à l’air. Évitez les herbes aquatiques et gardez les outils en main.",
                TOOLS, location="if block ~ ~ ~ minecraft:water",
            ),
            Chapter(
                "La rivière souterraine",
                "Sous la ligne bleue, Nori a tracé un escalier. Son dernier palier est enfoui bien en dessous du niveau de la mer.",
                "Descendez à Y 40 ou plus bas. Réunissez sous terre une torche, un bloc de pierres, un four et un établi.",
                "Depuis la mer, descendez environ 25 blocs en escalier éclairé. Gardez le four et l’établi dans les mains.",
                ("torch", "cobblestone", "furnace", "crafting_table"), location="if entity @s[y=-64,dy=104]",
            ),
            Chapter(
                "Le nord perdu",
                "Une aiguille rouge flotte sur la carte. Pour qu’elle retrouve le nord, Nori vous demande de fabriquer ses instruments.",
                "Réunissez une boussole, un seau d’eau, une lanterne et une pioche en fer. Vous pouvez sortir de la grotte.",
                "Mine la redstone avec la pioche en fer. Entoure une poudre de quatre lingots de fer pour la boussole.",
                GEAR,
            ),
            Chapter(
                "Au-dessus de la brume",
                "L’aiguille tremble. Une ligne en pointillé grimpe le flanc de la montagne. C’est ici que Nori a perdu la piste.",
                "Montez ensemble à Y 80 ou plus haut avec les quatre instruments. Préparez une plateforme stable.",
                "Une colline ou un escalier construit à vingt blocs au-dessus de la mer suffit. Garde le seau plein.",
                GEAR, location="if entity @s[y=80,dy=240]",
            ),
            Chapter(
                "Le delta du ciel",
                "Le carnet de Nori indique quatre bornes. La boussole repose sur l’établi. L’eau alourdit le sable. La lanterne fuit le four.",
                "En hauteur, posez un établi, un four, un bloc de pierres et du sable. Montez dessus avec le bon instrument.",
                "Boussole sur établi, seau d’eau sur sable, lanterne sur pierres et pioche en fer sur four. Restez au-dessus de Y 80.",
                GEAR, ("crafting_table", "sand", "cobblestone", "furnace"), "if entity @s[y=80,dy=240]",
            ),
        ),
        "Du seau s’élève un fil de brume. Il rejoint un nuage qui arrose la vallée. Nori avait dessiné les deux moitiés "
        "du voyage de l’eau ! Sur la carte, vous inscrivez vos quatre noms à la source de la rivière invisible.",
    ),
}


def campaigns() -> list[dict]:
    return [
        dict(id=key, title=s.title, description=s.intro, difficulty=s.difficulty, family=s.family,
             duration=s.duration, hint="Six chapitres à quatre. Ouvrez le chat pour lire les indices.",
             start="Créez un monde de survie normal. J2, J3 et J4 rejoignent J1. " + CIRCLE + " " + s.chapters[0].goal,
             limits="Il faut exactement quatre joueurs hors spectateurs. Le chapitre reste en mémoire si quelqu’un part. "
                    "Le chat rappelle la consigne après 45 s puis donne un indice après 90 s. Le mode Paisible convient. "
                    "Créez un nouveau monde pour recommencer.")
        for key, s in STORIES.items()
    ]


def _text(message, color):
    return json.dumps({"text": message, "color": color}, ensure_ascii=False)


def _chat(message, color="white"):
    return "tellraw @a " + _text(message, color)


def _commands(key, story):
    ns = "batocera_" + key
    score = "bt4_" + key
    last = len(story.chapters) + 1
    # Une seule boucle par monde, même après /reload. Aucune identité de joueur
    # dans le score du chapitre, donc une reconnexion ne prend jamais un rôle en otage.
    schedule = f"schedule function {ns}:pulse 1s replace"
    yield "load", [
        f"scoreboard objectives add {score} dummy",
        f"execute unless score #chapter {score} matches 1..{last} run scoreboard players set #chapter {score} 1",
        f"scoreboard players set #before {score} -1",
        schedule,
    ]
    yield "pulse", [
        f"execute store result score #count {score} if entity {ACTIVE}",
        # Après avoir rouvert une sauvegarde terminée, attendre l’arrivée de
        # l’hôte pour rappeler le dénouement, puis arrêter le planificateur.
        f"execute if score #chapter {score} matches {last} if entity @a run function {ns}:announce",
        f"execute unless score #count {score} = #before {score} unless score #count {score} matches 4 "
        f"unless score #chapter {score} matches {last} run " +
        _chat(f"{story.title} · En attente de quatre joueurs. Le chapitre est conservé.", "yellow"),
        f"execute unless score #count {score} = #before {score} if score #count {score} matches 4 "
        f"unless score #chapter {score} matches {last} run function {ns}:resume",
        f"scoreboard players operation #before {score} = #count {score}",
        f"execute if score #count {score} matches 4 if score #chapter {score} matches 1..{last-1} run function {ns}:play",
        f"execute if score #chapter {score} matches {last} unless entity @a run {schedule}",
        f"execute unless score #chapter {score} matches {last} run {schedule}",
    ]
    yield "resume", [
        f"execute if score #chapter {score} matches 1..{last-1} run " + _chat(CIRCLE, "yellow"),
        f"function {ns}:announce",
    ]
    yield "announce", [
        f"scoreboard players set #time {score} 0",
        f"scoreboard players set #previous {score} -1",
        *[f"execute if score #chapter {score} matches {i} run function {ns}:chapter/{i}/read"
          for i in range(1, last)],
        f"execute if score #chapter {score} matches {last} run " + _chat(f"{story.title} · Épilogue", "gold"),
        f"execute if score #chapter {score} matches {last} run " + _chat(story.ending, "green"),
    ]
    yield "next", [
        f"scoreboard players add #chapter {score} 1",
        f"function {ns}:announce",
    ]
    # La distance est mesurée depuis un membre du groupe et dans sa dimension.
    # En restant à quatre blocs d’un même point, chaque paire est à huit blocs maximum.
    yield "play", [
        f"scoreboard players add #time {score} 1",
        f"execute at @a[gamemode=!spectator,limit=1] store result score #near {score} "
        "if entity @a[gamemode=!spectator,distance=..8]",
        # Ordre décroissant pour ne jamais franchir deux chapitres dans la même seconde.
        *[f"execute if score #chapter {score} matches {i} run function {ns}:chapter/{i}/check"
          for i in range(last - 1, 0, -1)],
    ]
    progress = json.dumps(["", {"text": "Positions ", "color": "aqua"},
                           {"score": {"name": "#ready", "objective": score}, "color": "aqua"},
                           {"text": " / 4", "color": "aqua"}], ensure_ascii=False)
    yield "status", [
        f"execute unless score #near {score} matches 4 run title @a actionbar " +
        _text("Rapprochez-vous à quatre", "yellow"),
        f"execute if score #near {score} matches 4 run title @a actionbar " + progress,
        f"scoreboard players operation #previous {score} = #ready {score}",
    ]
    for i, stage in enumerate(story.chapters, 1):
        heading = f"{i}/{last-1} · {stage.title}"
        goal = _chat(stage.goal, "aqua")
        yield f"chapter/{i}/read", [_chat(heading, "gold"), _chat(stage.story), goal]
        checks = [
            f"execute if score #time {score} matches 45 run " + goal,
            f"execute if score #time {score} matches 90.. run " + _chat(stage.help, "yellow"),
            f"execute if score #time {score} matches 90.. run scoreboard players set #time {score} 0",
            f"scoreboard players set #ready {score} 0",
        ]
        for n, item in enumerate(stage.items):
            # Un même indice présenté par plusieurs personnes ne compte qu’une fois.
            conditions = [f"if items entity @s weapon.mainhand minecraft:{item}"]
            if stage.ground:
                conditions.append("if block ~ ~-1 ~ minecraft:" + stage.ground[n])
            if stage.location:
                conditions.append(stage.location)
            checks.extend([
                f"scoreboard players set #found {score} 0",
                f"execute if score #near {score} matches 4 as {ACTIVE} at @s " +
                " ".join(conditions) + f" run scoreboard players set #found {score} 1",
                f"scoreboard players operation #ready {score} += #found {score}",
            ])
        checks.extend([
            f"execute unless score #previous {score} = #ready {score} run function {ns}:status",
            f"execute if score #time {score} matches 45 run function {ns}:status",
            f"execute if score #ready {score} matches 4 run function {ns}:next",
        ])
        yield f"chapter/{i}/check", checks


def build(key: str, path: Path):
    if key not in STORIES:
        raise ValueError(f"Campagne inconnue « {key} ».")
    story = STORIES[key]
    ns = "batocera_" + key
    with ZipFile(path, "w") as pack:
        _write(pack, "pack.mcmeta", {"pack": {
            "description": story.title, "min_format": [121, 0], "max_format": [121, 0],
        }})
        _write(pack, "data/minecraft/tags/function/load.json", {"values": [f"{ns}:load"]})
        for name, commands in _commands(key, story):
            _write(pack, f"data/{ns}/function/{name}.mcfunction", "\n".join(commands) + "\n")
