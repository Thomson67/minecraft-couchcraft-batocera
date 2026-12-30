"""Re26 Fabric. Installation locale à partir des seules portions non musicales."""
import hashlib
import json
import stat
from tempfile import TemporaryFile
from zipfile import BadZipFile, ZipFile, ZipInfo

BASE = "assets/twilightforest/"
SONS = BASE + "sounds.json"
REPERTOIRE = BASE + "sounds/music/"
PISTES = frozenset(("findings", "home", "maker", "motion", "radiance", "steps",
                    "superstitious", "thread", "wayfarer"))
OMIS = {REPERTOIRE + nom + ".ogg" for nom in PISTES}
AMBIANCE = "music.twilightforest.twilight_forest"
DISQUE = "music_disc.twilightforest."
PREFIXE = "twilightforest:music/"


def verifier(condition):
    if not condition:
        raise ValueError("Format du portage The Twilight Forest inattendu.")


def sans_musique(data):
    """Garder les événements pour les registres et les disques, sans fichier manquant."""
    sons = json.loads(data)
    verifier(isinstance(sons, dict))
    evenements = {AMBIANCE: PISTES, **{DISQUE + nom: {nom} for nom in PISTES}}
    for nom, pistes in evenements.items():
        liste = sons[nom]["sounds"]
        verifier(len(liste) == len(pistes) and {s["name"] for s in liste} == {PREFIXE + p for p in pistes})
        sons[nom]["sounds"] = []
    result = json.dumps(sons, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    verifier(PREFIXE.encode() not in result)
    return result


def intervalles(archive, taille):
    """Repérer les enregistrements à omettre sans en lire le contenu."""
    entries = sorted(archive.infolist(), key=lambda e: e.header_offset)
    verifier(0 < len(entries) < 50000 and 0 < archive.start_dir < taille)
    verifier(sum(e.file_size for e in entries) <= 256 * 1024**2)
    vus = set()
    debut = 0
    resultat = []
    for i, entry in enumerate(entries):
        name = entry.filename
        fin = entries[i+1].header_offset if i+1 < len(entries) else archive.start_dir
        verifier(name not in vus and name == entry.orig_filename and "\\" not in name
                 and not any(p in {"", ".", ".."} for p in name.rstrip("/").split("/"))
                 and not stat.S_ISLNK(entry.external_attr >> 16)
                 and 0 <= entry.header_offset < fin <= archive.start_dir
                 and entry.header_offset + 30 + entry.compress_size <= fin)
        vus.add(name)
        if name.startswith(REPERTOIRE) and not entry.is_dir():
            verifier(name in OMIS)
            if debut < entry.header_offset:
                resultat.append((debut, entry.header_offset))
            debut = fin
        elif not entry.is_dir():
            verifier(not name.upper().endswith((".SF", ".RSA", ".DSA", ".EC")))
    verifier(OMIS.issubset(vus) and {SONS, "fabric.mod.json"}.issubset(vus))
    resultat.append((debut, taille))
    return resultat


def assembler(source, cible, spec):
    """ZIP non recompressé, reproductible sur les différentes versions de Batocera."""
    with ZipFile(source) as jar:
        attendus = [(a, b) for a, b, _ in spec["sans_musique"]["portions"]]
        verifier(intervalles(jar, spec["size"]) == attendus)
        verifier(json.loads(jar.read("fabric.mod.json"))["id"] == "twilightforest")
        with ZipFile(cible, "x") as sortie:
            for entry in jar.infolist():
                nom = entry.filename
                if nom.startswith(REPERTOIRE):
                    continue
                contenu = jar.read(entry)
                if nom == SONS:
                    contenu = sans_musique(contenu)
                item = ZipInfo(nom, (2000, 1, 1, 0, 0, 0))
                item.create_system = 3
                item.external_attr = (0o40755 << 16 | 0x10) if entry.is_dir() else 0o100644 << 16
                sortie.writestr(item, contenu)


def fetch_twilight(spec, target):
    """La vérification du fichier assemblé précède aussi son entrée dans le lot du catalogue."""
    from plages_github import lire_portions

    verifier(spec.get("kind") == "fabric" and spec.get("mod_id") == "twilightforest")
    cfg = spec["sans_musique"]
    with TemporaryFile(dir=target.parent) as source:
        lire_portions(spec, source)
        try:
            assembler(source, target, spec)
            verifier(target.stat().st_size == cfg["size"])
            h = hashlib.sha256()
            with target.open("rb") as f:
                for block in iter(lambda: f.read(256 * 1024), b""):
                    h.update(block)
            verifier(h.hexdigest() == cfg["sha256"])
        except (BadZipFile, KeyError, TypeError, ValueError):
            raise ValueError("The Twilight Forest · Assemblage incorrect. Réessaie ou utilise le JAR original dans imports.") from None
