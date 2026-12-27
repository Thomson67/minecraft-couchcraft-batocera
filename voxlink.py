"""Lecture seule de l’annuaire public de VoxLink Fabric. Le jeu gère tous les salons."""
from http.client import HTTPException
from urllib.request import build_opener, HTTPRedirectHandler, Request
import json
from threading import Event

HOST = "link.voxdev.top"
PATH = "/?route=/room/list&page={}&size=100&clientType=mod&loader=fabric"
MAX_BYTES = 2 ** 20


class DirectoryError(Exception):
    """Ne pas remonter les réponses ou messages de tiers dans le menu."""


class _RefuseRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise DirectoryError


class Client:
    def __init__(self):
        self.cancelled = Event()

    def cancel(self):
        self.cancelled.set()

    def _page(self, index):
        # Ni redirection, ni secret, ni nom de joueur, ni code privé dans cette requête.
        url = "https://" + HOST + PATH.format(index)
        try:
            request = Request(url, headers={
                "Accept": "application/json", "User-Agent": "Thomson67/minecraft-couchcraft-batocera",
                "Cache-Control": "no-cache",
                "X-VoxLink-Version": "1.2.4-26.3",
            })
            with build_opener(_RefuseRedirect).open(request, timeout=10) as response:
                if response.status != 200:
                    raise DirectoryError
                data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise DirectoryError
            result = json.loads(data)
            if not isinstance(result, dict) or result.get("success") is not True:
                raise DirectoryError
            page = result.get("data")
            if not isinstance(page, dict) or not isinstance(page.get("rooms"), list):
                raise DirectoryError
            return page
        except (OSError, HTTPException, ValueError, RecursionError):
            raise DirectoryError from None

    def lobby(self):
        rooms = {}
        # Borne le travail même si le service renvoie toujours une première page pleine.
        received = 0
        for index in range(1, 6):
            if self.cancelled.is_set():
                raise DirectoryError
            page = self._page(index)
            if self.cancelled.is_set():
                raise DirectoryError
            rows = page["rooms"]
            for row in rows[:100]:
                if (isinstance(row, dict) and isinstance(row.get("code"), str)
                        and row.get("visible", True) is True
                        and row.get("hasPassword", False) is False):
                    rooms[row["code"]] = row
            # L'annuaire peut plafonner la taille des pages. Compter aussi les
            # entrées filtrées, car elles sont incluses dans le total du serveur.
            received += len(rows)
            total = page.get("total")
            if not rows or type(total) is not int or received >= total:
                break
        return list(rooms.values())
