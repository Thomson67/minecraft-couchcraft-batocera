"""Modèles YSM livrés avec le port. Voir modeles-3d/ysm/CREDITS.md."""
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple


class Model(NamedTuple):
    name: str
    file: str
    license: str
    digest: str


# Les identifiants sont enregistrés dans le vestiaire, indépendamment du nom
# traduit, de la position de la case et de l'installation de Wine Fox.
MODELS = {
    "bonus-knight": Model("Super chevalier", "knight.zip", "CC0",
                          "5e507d0645e72982b36758ccfad610473b0b0309a01efd11b0ec830a82adf35a"),
    "bonus-nayto": Model("NaytoTime", "nayto.zip", "CC BY 4.0",
                         "a02cf0222fefe831fb3badf00a0c5e62dc17fbcce2ad88f82cb026dc8def7b77"),
    "bonus-reme": Model("Reme", "reme.zip", "CC BY 4.0",
                        "988691955f02e298bab6257d0dad164e2738ce5af4055a1e75ad196a6c996599"),
    "bonus-mame": Model("Mamehinata", "mame.zip", "CC BY 4.0",
                        "7bbd9f0470436d5d312e0c3f98701d840c8acbdff76c1e1cff3449d77a75a1a9"),
    "bonus-bloc": Model("Bloc animé", "bloc.zip", "CC0",
                        "78441f3c3835cc268d2b9b5e3df2305dd76eb7842bc21054466e8f7dda686362"),
    "bonus-escanor": Model("Escanor", "escanor.ysm", "CC0",
                           "96970da71b91972f6011ae50224e5b2723ecb78002544600494eca55301e4846"),
    "bonus-changli": Model("Changli", "changli.ysm", "CC BY-NC-SA 4.0",
                           "4fae14c393cd8a69b892f555807dad2f1e28717472f6278a1788c60e60c4e5d7"),
    "bonus-wukong": Model("Sun Wukong", "wukong.ysm", "CC BY-NC-SA 4.0",
                          "8e149d67ad621c03fba05b9f04817bdba2c8d1c3fe0c84e6433807485168105e"),
    "bonus-teio": Model("Tokai Teio", "teio.ysm", "CC BY-NC-SA 4.0",
                        "8d0cd8d4dc86c077c50d77d5f90bd7d7e26e134030ac4dc716841f1cea77e9ac"),
}
FOLDER = "modeles-3d/ysm"
ROOT = Path(__file__).resolve().parent / FOLDER
FILES = ("ysm_collection.py", f"{FOLDER}/CREDITS.md",
         *(f"{FOLDER}/{m.file}" for m in MODELS.values()),
         *(f"{FOLDER}/{m.file[:-4]}.png" for m in MODELS.values() if m.file.endswith(".zip")))


def panel():
    for key, model in MODELS.items():
        portrait = (ROOT / model.file).with_suffix(".png") if model.file.endswith(".zip") else None
        yield dict(id=key, name=model.name, preview=portrait, pack="YSM · " + model.license)


def pack(key):
    """Seuls les fichiers explicitement référencés peuvent entrer dans une session."""
    model = MODELS[key]
    path = ROOT / model.file
    if not ROOT.is_symlink() and not path.is_symlink() and path.is_file() and 0 < path.stat().st_size <= 16 * 1024**2:
        data = path.read_bytes()
        if sha256(data).hexdigest() == model.digest:
            return path.suffix, data
    raise ValueError(f"Modèle YSM absent ou modifié · {model.name}. Réinstalle le catalogue.")
