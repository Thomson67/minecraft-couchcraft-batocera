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
    "bonus-mili": Model("Mili", "mili.zip", "CC BY 4.0",
                        "fb107c1cd20b78a71476d1f1d7d569d3f09751770cba8ead6f4d841a6a118bd1"),
    "bonus-anan": Model("AnAn", "anan.zip", "CC BY-SA 4.0",
                        "98348053d792846c9dfcfcf24eec6db2ee9b5e4d9e7bfe392de1cce12a461df9"),
    "bonus-vivi": Model("Vivi", "vivi.zip", "CC BY-NC 4.0",
                        "b834033b0333bcf89026123b69049c7df2f8a341c3fab0d94945158dac800a29"),
    "bonus-gemini-pixel": Model("Gemini · Glace 256", "gemini-pixel.zip", "CC BY-NC-SA 4.0",
                                "a34100067a6d80d1056dd2271ca9f754b4dd82a0f3d79a2e80ec249379bea42d"),
    "bonus-gemini": Model("Gemini · Étoiles 1024", "gemini.zip", "CC BY-NC-SA 4.0",
                          "2529002dcc2c5bcf1e9f84a28075b48d0a4dc70cf10f632eac29f7b8f3f064a9"),
    "bonus-fox-black": Model("Renard noir · 3 queues", "fox-black.zip", "CC BY-NC-SA 4.0",
                             "98965726b214dd4646698cf19960e3d5e39729d34b15e26c4c255db2b783d378"),
    "bonus-fox-white": Model("Renard blanc · 3 queues", "fox-white.zip", "CC BY-NC-SA 4.0",
                             "4a493469723f9657081f02a875e605f860ef5dffc551e287b7d3075d41e7eb61"),
    "bonus-water": Model("Fontaine à eau", "water.zip", "CC BY-NC-SA 4.0",
                         "6f826fffb67ebb8a55a6eb080660fca7ace4f5e534686623e1d93d55362891c3"),
    "bonus-silver": Model("Silver Bell", "silver.zip", "CC BY-NC-ND 4.0",
                          "265c29c1c987ed14fb46022dcb8d9788f9995806746d52672bafbedcd674d58a"),
    "bonus-basstt": Model("Basstt", "basstt.zip", "CC BY 4.0",
                          "5d3d9dbffca2bd875173616dda0b8d32b0a463ed3067343a86efc84e8456eb5a"),
    "bonus-niya": Model("Niya", "niya.ysm", "CC BY-NC-SA 4.0",
                        "d46692206706a770fd30a8cba585cfd08cf2d40f500269a39680393ad5ea77c9"),
    "bonus-skull": Model("Skull Hoodie Girl", "skull.zip", "CC BY-NC-SA 4.0",
                         "d5367ad19872afbdbfabe62da436c680ac78ef34741d08a3973a59c6e0e8b5c2"),
    "bonus-shanyan": Model("Shanyan · Commandant", "shanyan.zip", "CC0",
                           "e4acee1ccad15f3bf375a3949f7b2cc932a41ce9d0fc00bce33fc8b9fb01632a"),
    "bonus-ankh": Model("Ankh · Default Boy", "ankh.zip", "CC0",
                        "bfe24c79b2a9afefbed2a49eac5b325adc7c6e3d36c42ac0b00cd52c63173a5a"),
    "bonus-mubai": Model("Mubai", "mubai.ysm", "CC BY-NC-SA 4.0",
                         "61ef35fe544c274c9d20c92b7229e2fc745acc604575dac4d6fb4742632b47d2"),
    "bonus-baixi": Model("Baixi", "baixi.zip", "CC BY-NC-SA 4.0",
                         "fe4f390b81be20963dd9f00715d67f9c90448130eb7cce51c87ed99063e41796"),
    "bonus-baigeli": Model("Bai Geli Greer", "baigeli.ysm", "CC BY-NC-SA 4.0",
                           "ff917f9d8e2c5590919eceb48a68ee364360b2774de6e1cd00d8e9b41e3505e6"),
    "bonus-jiuhu": Model("Mecha Girl Jiu Hu", "jiuhu.zip", "CC BY-NC-SA 4.0",
                         "e9d9416af09be13b1f54c3766d90f1bd7111e898fabbf992829555667b81d5bd"),
    "bonus-catdad": Model("CatDad", "catdad.zip", "CC0",
                          "021f683f3b0067768f2d432882267edd7ef9122c24cd2a052d0238a071560efd"),
    "bonus-riru": Model("Riru", "riru.zip", "CC BY-NC-SA 4.0",
                        "f833092434d6fc0e3d740c5e134057a63cbda6cb0d2f8ff66a0948b5f7d53664"),
    "bonus-xueyuan": Model("Xueyuan", "xueyuan.ysm", "CC0",
                           "831102311a4d476d89da6f55bcc3299e646ca999c3e54723cc30560084108641"),
    "bonus-pigeon": Model("Pigeon fou", "pigeon.ysm", "CC0",
                          "53083c0532658c5575aa62deacbc7aa95285b234c1d2007ae8264525213828d3"),
    "bonus-tangguotu": Model("Lapin bonbon", "tangguotu.ysm", "CC BY-NC-SA 4.0",
                             "f92e8d9199d7803cd25fc2aab171703518fcca61cd803a4c8bd8ab04b760fbb3"),
}
FOLDER = "modeles-3d/ysm"
ROOT = Path(__file__).resolve().parent / FOLDER
FILES = ("ysm_collection.py", f"{FOLDER}/CREDITS.md",
         *(f"{FOLDER}/{m.file}" for m in MODELS.values()),
         *(f"{FOLDER}/{m.file[:-4]}.png" for m in MODELS.values()))


def panel():
    for key, model in MODELS.items():
        portrait = (ROOT / model.file).with_suffix(".png")
        if portrait.is_symlink() or not portrait.is_file():
            portrait = None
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
