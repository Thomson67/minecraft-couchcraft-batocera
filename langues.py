"""Traductions hors ligne du catalogue et langue des mondes lancés par le port."""
import json
from pathlib import Path
import re

import langues_operations

LANGUAGES = {"fr": "Français", "en": "English", "de": "Deutsch", "es": "Español", "it": "Italiano"}
MINECRAFT = {"fr": "fr_fr", "en": "en_us", "de": "de_de", "es": "es_es", "it": "it_it"}
ART = Path(__file__).resolve().parent / "interface"
DICTIONARIES = ("guide", "modes", "aventures")
FILES = ("langues.py", "langues_operations.py", "legendes.py", "interface/libelles.json") + tuple(
    f"interface/{name}-{code}.json" for name in DICTIONARIES for code in LANGUAGES if code != "fr")


def preference(manager):
    path = manager.folder / "langue"
    try:
        if path.is_file() and not path.is_symlink():
            code = path.read_text().strip()
            if code in LANGUAGES:
                return code
    except (OSError, ValueError):
        pass
    return "fr"


def save(manager, code):
    path = manager.folder / "langue"
    if path.is_symlink() or code not in LANGUAGES:
        raise ValueError("Langue incorrecte.")
    manager.base.write_atomic(path, (code + "\n").encode())


def apply(manager, game, data):
    """Conserver les autres propriétés du jeu, même dans une partie existante."""
    path = game / "options.txt"
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Fichier de réglages inattendu · {path}")
    before = path.read_bytes() if path.exists() else b"version:5023\n"
    language = b"lang:" + MINECRAFT[preference(manager)].encode()
    lines = before.splitlines(keepends=True)
    found = False
    result = []
    for line in lines:
        if line.startswith(b"lang:"):
            if not found:
                result.append(language + line[len(line.rstrip(b"\r\n")):])
            found = True
        else:
            result.append(line)
    after = b"".join(result)
    if not found:
        separator = b"\r\n" if b"\r\n" in before else b"\n"
        if after and not after.endswith(b"\n"):
            after += separator
        after += language + separator
    if after != before:
        manager.base.write_atomic(path, after)
    # Le binaire intermédiaire 1.0.3 ne gère qu’anglais et russe.
    settings = data / "launcher_settings.json"
    if settings.is_file() and not settings.is_symlink():
        config = json.loads(settings.read_text())
        if config.get("lang") == "ru":
            config["lang"] = "en"
            manager.base.write_atomic(settings, (json.dumps(config, ensure_ascii=False, indent=2) + "\n").encode())


class Text:
    def __init__(self, code):
        self.code = code
        self.lookup = {}
        if code != "fr":
            for group in DICTIONARIES:
                self.lookup.update(json.loads((ART / f"{group}-{code}.json").read_text(encoding="utf-8")))
            index = list(LANGUAGES).index(code) - 1
            labels = json.loads((ART / "libelles.json").read_text(encoding="utf-8"))
            self.lookup.update({source: strings[index] for source, strings in labels.items()})

    def __call__(self, text):
        if not text or self.code == "fr":
            return text
        if text in self.lookup:
            return self.lookup[text]
        local = langues_operations.traduire(text, self.code)
        if local != text:
            return local
        if "\n" in text:
            return "\n".join(self(line) for line in text.split("\n"))
        if " · " in text:
            return "".join(part if i % 2 else self(part)
                           for i, part in enumerate(re.split(r"( +· +)", text)))
        prefix = "Version du contenu "
        if text.startswith(prefix):
            return self(prefix.rstrip()) + " " + text[len(prefix):]
        if text.startswith("Dans Solo, ouvre ta sauvegarde ou crée un monde en survie. "):
            import survie
            for mod in survie.MODS.values():
                text = text.replace(mod[3], self(mod[3]))
            intro = "Dans Solo, ouvre ta sauvegarde ou crée un monde en survie."
            return self(intro) + text[len(intro):]
        return text
