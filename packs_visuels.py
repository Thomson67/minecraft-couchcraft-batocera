"""Installation locale des seules ressources visuelles des versions vérifiées sur Modrinth."""
import hashlib
from http.client import HTTPException
from pathlib import Path
import stat
from tempfile import TemporaryFile
from urllib.parse import quote
from urllib.request import build_opener, HTTPRedirectHandler, Request
from zipfile import ZipFile, ZipInfo


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def read_part(client, url, tag, total, start, stop, digest, output):
    # L'index de fin est exclusif, contrairement à la borne HTTP.
    bounds = f"{start}-{stop-1}"
    headers = {"User-Agent": "Thomson67/minecraft-couchcraft-batocera/catalogue",
               "Range": "bytes=" + bounds, "Accept-Encoding": "identity", "If-Match": tag}
    with client.open(Request(url, headers=headers), timeout=40) as response:
        if (response.status != 206 or response.headers.get("ETag") != tag or
                response.headers.get("Content-Range") != f"bytes {bounds}/{total}" or
                response.headers.get("Content-Encoding", "identity") != "identity"):
            raise ValueError("Le serveur ne fournit pas la portion attendue du pack.")
        remaining = stop - start
        output.seek(start)
        hasher = hashlib.sha256()
        while remaining:
            chunk = response.read(min(remaining, 256 * 1024))
            if not chunk:
                raise ValueError("Téléchargement incomplet.")
            hasher.update(chunk)
            output.write(chunk)
            remaining -= len(chunk)
        if hasher.hexdigest() != digest:
            raise ValueError("Le contenu de la portion reçue a changé.")


def assemble(source, target):
    """ZIP reproductible indépendamment de la version de zlib et de la date."""
    allowed = {".png", ".mcmeta", ".json", ".cpmmodel", ".fsh", ".vsh", ".glsl", ".jem"}
    seen, size = set(), 0
    with ZipFile(source) as src, ZipFile(target, "x") as dest:
        for entry in src.infolist():
            name = entry.filename
            if entry.is_dir() or "/sounds/" in name or name.endswith("/sounds.json"):
                continue
            size += entry.file_size
            if (Path(name).suffix not in allowed or "\\" in name or name in seen or
                    any(p in {"", ".", ".."} for p in name.split("/")) or
                    stat.S_ISLNK(entry.external_attr >> 16) or size > 64 * 1024**2):
                raise ValueError("Contenu inattendu dans le pack visuel.")
            seen.add(name)
            item = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            dest.writestr(item, src.read(entry))
        if "pack.mcmeta" not in seen:
            raise ValueError("Pack sans métadonnées.")


def fetch_visual(spec, target):
    # Les deux intervalles ont été examinés pour cette version précise. La zone
    # intermédiaire est absente, même du fichier temporaire. Aucun repli vers un GET complet.
    cfg = spec["visual"]
    first, last = cfg["prefix_end"], cfg["suffix_start"]
    total = spec["size"]
    if spec["kind"] != "resources" or not 0 < first < last < total:
        raise ValueError("Portions du pack invalides.")
    url = ("https://cdn.modrinth.com/data/" + quote(spec["project"], safe="") +
           "/versions/" + quote(spec["version_id"], safe="") + "/" + quote(spec["file"], safe=""))
    client = build_opener(NoRedirect)
    tag = '"' + cfg["etag"] + '"'
    with TemporaryFile(dir=target.parent) as partial:
        try:
            read_part(client, url, tag, total, 0, first, cfg["prefix_sha256"], partial)
            read_part(client, url, tag, total, last, total, cfg["suffix_sha256"], partial)
        except (OSError, HTTPException, ValueError) as error:
            raise ValueError(f"Modrinth · {error} Réessaie ou dépose {spec['file']} dans catalogue/imports.") from error
        assemble(partial, target)
