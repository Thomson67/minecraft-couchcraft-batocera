"""Préparation de Minecraft Java 26.3 et Fabric avant le choix du processus de jeu."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import threading

import lancement
from telechargements_jeu import Cache

MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
MAVEN = "https://maven.fabricmc.net/"
LOADER = "0.20.1"
LIMIT = 4 * 1024**2


def _check(condition):
    if not condition:
        raise ValueError("Données de jeu inattendues.")


def _directory(folder):
    _check(folder.is_absolute() and folder.resolve() == folder)
    folder.mkdir(exist_ok=True, parents=True)
    return folder


def _linux(library):
    rules = library.get("rules")
    if rules is None:
        return True
    allowed = False
    for rule in rules:
        target = rule.get("os", {})
        if (target.get("name", "linux") == "linux" and target.get("arch", "x86_64") in ("x86_64", "amd64")
                and not rule.get("features") and not target.get("version")):
            allowed = rule["action"] == "allow"
    return allowed


def _maven(name):
    parts = name.split(":")
    _check(len(parts) in (3, 4) and all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.+~-]*", p) for p in parts))
    group, artifact, version = parts[:3]
    _check(".." not in group and not group.endswith("."))
    return "/".join([group.replace(".", "/"), artifact, version, "-".join(parts[1:]) + ".jar"])


def _libraries(cache, root, vanilla, fabric, loader):
    # Comme CLauncher 1.0.3, placer Fabric en premier et garder les JAR natives-linux
    # sur le classpath. En 26.3 ces fichiers sont des artifacts à part entière.
    plan = {}
    seen_loader = False
    for lib in fabric["libraries"]:
        _check(lib["url"] == MAVEN)
        name = lib["name"]
        rel = _maven(name)
        url = MAVEN + rel
        sha256 = lib.get("sha256")
        if name == "net.fabricmc:fabric-loader:" + loader:
            seen_loader = True
            if not sha256:
                sha256 = cache.read(url + ".sha256", 256).decode("ascii").strip()
        plan[root / "libraries" / rel] = dict(url=url, size=lib.get("size"), sha1=lib.get("sha1"), sha256=sha256)
    _check(seen_loader)
    version = root / "versions" / vanilla["id"]
    for lib in vanilla["libraries"]:
        if not _linux(lib):
            continue
        file = lib["downloads"]["artifact"]
        rel = _maven(lib["name"])
        _check(file["path"] == rel and file["url"] == "https://libraries.minecraft.net/" + rel)
        plan[version / "libraries" / rel] = dict(url=file["url"], sha1=file["sha1"], size=file["size"])
    client = vanilla["downloads"]["client"]
    _check(client["url"] == "https://piston-data.mojang.com/v1/objects/" + client["sha1"] + "/client.jar")
    plan[version / (vanilla["id"] + ".jar")] = dict(url=client["url"], sha1=client["sha1"], size=client["size"])
    return plan


def _assets(root, index):
    plan = {}
    objects = index["objects"]
    _check(isinstance(objects, dict) and 0 < len(objects) <= 50000)
    for name, spec in objects.items():
        # Les musiques et disques restent ceux déjà présents sur la machine.
        if any(part.startswith(("music", "record", "disc", "jukebox")) for part in name.lower().split("/")):
            continue
        digest = spec["hash"]
        _check(re.fullmatch("[0-9a-f]{40}", digest))
        relative = digest[:2] + "/" + digest
        plan[root / "assets/objects" / relative] = dict(
            url="https://resources.download.minecraft.net/" + relative, sha1=digest, size=spec["size"])
    return plan


def _fetch(cache, plan, progress, phase):
    total = len(plan)
    with ThreadPoolExecutor(max_workers=8) as pool:
        tasks = [pool.submit(cache.ensure, path, **spec) for path, spec in plan.items()]
        try:
            for n, task in enumerate(as_completed(tasks), 1):
                task.result()
                if n == total or n % max(1, total // 50) == 0:
                    progress(phase, n * 100 // total)
        finally:
            for task in tasks:
                task.cancel()


def _check_assets(root, index, progress, cancel):
    # Les anciens profils CLauncher n'enregistrent parfois que l'identifiant.
    # N'utiliser pour une réparation qu'un index avec empreinte et taille.
    if not index.get("sha1") or not index.get("size"):
        return
    path = root / "assets/indexes" / (str(index["id"]) + ".json")
    _check(not path.is_symlink() and path.resolve().is_relative_to(root))
    if path.stat().st_size != index["size"] or index["size"] > LIMIT:
        raise FileNotFoundError
    data = path.read_bytes()
    if hashlib.sha1(data).hexdigest() != index["sha1"]:
        raise FileNotFoundError
    missing = {}
    for asset, spec in _assets(root, json.loads(data)).items():
        if cancel.is_set():
            raise InterruptedError
        if not asset.is_file() or asset.stat().st_size != spec["size"]:
            missing[asset] = spec
    if missing:
        cache = Cache(root, cancel)
        try:
            _fetch(cache, missing, progress, "assets")
        finally:
            cache.close()


def _download(base, root, loader, progress, cancel):
    mc = base.VERSION
    _check(mc == "26.3")
    version = f"fabric-loader-{loader}-{mc}"
    folder = root / "versions" / version
    cache = Cache(root, cancel)
    try:
        progress("metadata", 0)
        manifest = json.loads(cache.read(MANIFEST))
        record, = (r for r in manifest["versions"] if r["id"] == mc and r["type"] == "release")
        _check(record["url"].startswith("https://piston-meta.mojang.com/"))
        # Vérifier les métadonnées en cache séparément, sans remplacer le JSON de
        # CLauncher par un téléchargement incomplet.
        raw = cache.ensure(root / ".couchcraft" / (mc + ".json"), record["url"], record["sha1"], limit=LIMIT)
        vanilla = json.loads(raw.read_bytes())
        _check(vanilla["id"] == mc and vanilla["javaVersion"]["majorVersion"] == 25)
        fabric = json.loads(cache.read(f"https://meta.fabricmc.net/v2/versions/loader/{mc}/{loader}/profile/json"))
        _check(fabric["id"] == version and fabric["inheritsFrom"] == mc and fabric["mainClass"] == lancement.CLIENT)
        files = _libraries(cache, root, vanilla, fabric, loader)
        _fetch(cache, files, progress, "libraries")
        idx = vanilla["assetIndex"]
        _check(re.fullmatch("[0-9]+", idx["id"]) and idx["url"].startswith("https://piston-meta.mojang.com/"))
        index = cache.ensure(root / "assets/indexes" / (idx["id"] + ".json"),
                             idx["url"], idx["sha1"], idx["size"], limit=LIMIT)
        _fetch(cache, _assets(root, json.loads(index.read_bytes())), progress, "assets")
        if cancel.is_set():
            raise InterruptedError
        _directory(folder / "natives")
        # Un CLauncher déjà installé peut référencer un index plus ancien.
        # Garder le JSON vanilla et son index intacts pour les autres chargeurs.
        fabric["assetIndex"] = idx
        for identifier, data in ((mc, vanilla), (version, fabric)):
            path = root / "versions" / identifier / (identifier + ".json")
            _directory(path.parent)
            _check(not path.is_symlink())
            if not path.exists():
                base.write_atomic(path, json.dumps(data).encode())
            else:
                current = lancement.read_object(path)
                if identifier == mc:
                    _check(current["id"] == identifier)
                else:
                    _check(current.get("id", version) == version and current["inheritsFrom"] == mc)
                    if current.get("assetIndex") != idx:
                        current["assetIndex"] = idx
                        base.write_atomic(path, json.dumps(current).encode())
        return version, [], os.pathsep.join(map(str, files))
    finally:
        cache.close()


def _supports(key, loader):
    # Re26 embarque son port de Forge Config et exige Fabric Loader 0.20.0.
    return key != "twilightforest" or tuple(map(int, loader.split("."))) >= (0, 20, 0)


def _existing(base, key, data, root, wanted):
    # N'emprunter que les bibliothèques et les réglages JVM autorisés. Ni le
    # gameDir, ni le pseudo, ni le compte Microsoft du mode de référence.
    classic = base.data_dir(base.ROOT)
    for other in (classic, *sorted((base.ROOT / "profils").glob("*/.clauncher"))):
        if other == data or other.is_symlink() or other.parent.is_symlink():
            continue
        try:
            _, _, version, index, tuning, cp = lancement.fabric_runtime(base, other)
            if (wanted and wanted != version) or not _supports(key, lancement.fabric_version(version, base.VERSION)):
                continue
            # Rendre le profil autonome si l'autre mode est supprimé plus tard.
            jars = [Path(jar).resolve(strict=True) for jar in cp.split(os.pathsep)]
            if all(jar.is_relative_to(root) for jar in jars):
                return version, tuning, os.pathsep.join(map(str, jars)), index
        except (OSError, KeyError, TypeError, RuntimeError, ValueError):
            continue


def _prepare(manager, key, env, progress, cancel):
    base = manager.base
    data = Path(env["HOME"]) / ".clauncher"
    classic = base.data_dir(base.ROOT)
    game = manager.storage if key == "classic" else manager.profile(key)
    expected = classic if key == "classic" else base.ROOT / "profils" / key / ".clauncher"
    instance = data / "instances" / base.INSTANCE
    args = instance / "java-args.argfile"
    path = instance / "instance.json"
    shared = classic / "shared"
    _check(data == expected and instance.resolve() == instance and not path.is_symlink()
           and (instance / ".minecraft").resolve(strict=True) == game.resolve(strict=True)
           and not shared.is_symlink() and (data / "shared").resolve() == shared)
    try:
        _, _, version, index, _, _ = lancement.fabric_runtime(base, data)
        if _supports(key, lancement.fabric_version(version, base.VERSION)):
            _check_assets(shared, index, progress, cancel)
            return
    except FileNotFoundError:
        pass
    profile = lancement.read_object(path)
    config = lancement.read_object(data / "launcher_settings.json")
    mc = base.VERSION
    old = profile["version_id"]
    loader = lancement.fabric_version(old, mc)
    _check((old == mc or loader) and config["selected_version"] == mc and config["mod_loader"] == 1
           and profile["mc_version"] == mc and profile["mod_loader"] == "fabric"
           and type(profile["memory_mb"]) is int and 512 <= profile["memory_mb"] <= 4096
           and not args.is_symlink() and (not args.exists() or loader))
    root = _directory(shared)
    upgrade = loader and not _supports(key, loader)
    if upgrade:
        loader = None
    found = _existing(base, key, data, root, old if loader else None) if upgrade or not args.exists() else None
    if found:
        version, tuning, cp, index = found
        try:
            _check_assets(root, index, progress, cancel)
        except FileNotFoundError:
            loader = lancement.fabric_version(version, mc)
            found = None
    if not found:
        version, tuning, cp = _download(base, root, loader or LOADER, progress, cancel)
    if cancel.is_set():
        raise InterruptedError
    # Ne pas publier des paramètres incomplets. Une interruption entre les deux
    # écritures laisse une version valide dont les arguments peuvent être recréés.
    if version != old:
        profile["version_id"] = version
        base.write_atomic(path, (json.dumps(profile, indent=2) + "\n").encode())
    if upgrade or not args.exists():
        natives = root / "versions" / version / "natives"
        line = shlex.join([*tuning, f"-Djava.library.path={natives}", "-cp", cp])
        base.write_atomic(args, (line + "\n").encode())
    lancement.fabric_runtime(base, data)


def ensure(manager, key, env, progress=None, cancel=None):
    """Prêt hors réseau si possible. Les messages ne contiennent aucun identifiant."""
    from online import message
    import langues
    t = langues.Text(langues.preference(manager))

    def notify(step, percent):
        if progress:
            progress(message(t, step) + (f"  {percent} %" if percent else ""))

    try:
        _prepare(manager, key, env, notify, cancel if cancel is not None else threading.Event())
    except InterruptedError:
        raise ValueError(message(t, "cancelled")) from None
    except OSError as exc:
        full = exc.errno in (errno.ENOSPC, errno.EDQUOT)
        raise ValueError(message(t, "space" if full else "files")) from None
    except (ValueError, KeyError, TypeError, AttributeError, RuntimeError, OverflowError):
        raise ValueError(message(t, "files")) from None
