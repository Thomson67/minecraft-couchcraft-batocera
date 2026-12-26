"""Une session VoxLink transporte le jeu et les datagrammes de Simple Voice Chat.

Seuls deux lanceurs avec le vocal actif utilisent ce format. Les clients sans
vocal parlent directement le protocole Minecraft. Aucune adresse de destination
n'est transmise dans les messages, les deux extrémités sont locales et fixes.
"""
from contextlib import contextmanager, suppress
import select
import socket
import socketserver
import struct
import threading

LOCAL = "127.0.0.1"
PORT = 24456  # 24454 et 25565 sont réservés par le relais UDP natif de VoxLink.
MAGIC = b"\0CCV1"  # Une poignée de main Minecraft a toujours une longueur non nulle.
HEADER = struct.Struct("!BH")
GAME, VOICE = 1, 2
CHUNK = 16384
DATAGRAM = 4096


def open_guest():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((LOCAL, PORT))
        return sock
    except OSError:
        sock.close()
        raise


def _receive(stream, size):
    data = bytearray()
    while len(data) < size:
        chunk = stream.recv(size - len(data))
        if not chunk:
            raise ConnectionError("VoxLink")
        data.extend(chunk)
    return bytes(data)


def relay(game, stream, udp, stop, *, guest):
    """Un flux par invité, avec une adresse source UDP distincte côté serveur."""
    peer = None
    udp.setblocking(False)
    if guest:
        # Le socket est réservé pendant toute la session. À la reconnexion,
        # ignorer les datagrammes restés en attente de l'ancien client.
        with suppress(BlockingIOError, ConnectionRefusedError):
            for _ in range(512):
                udp.recvfrom(DATAGRAM + 1)
        stream.sendall(MAGIC)
    while not stop.is_set():
        ready = select.select([game, stream, udp], [], [], .25)[0]
        if stream in ready:
            kind, length = HEADER.unpack(_receive(stream, HEADER.size))
            if length == 0 or length > (DATAGRAM if kind == VOICE else CHUNK) or kind not in (GAME, VOICE):
                return
            data = _receive(stream, length)
            if kind == GAME:
                game.sendall(data)
            else:
                # Un refus UDP ponctuel lors d'un changement de socket
                # vocal ne doit pas déconnecter le joueur de Minecraft.
                with suppress(BlockingIOError, ConnectionRefusedError):
                    if guest:
                        if peer:
                            udp.sendto(data, peer)
                    else:
                        udp.send(data)
        if udp in ready:
            try:
                packet, address = udp.recvfrom(DATAGRAM + 1)
            except (BlockingIOError, ConnectionRefusedError):
                packet, address = b"", None
            if 0 < len(packet) <= DATAGRAM and address[0] == LOCAL:
                if guest:
                    # Le client envoie son premier paquet d'initialisation avant toute réponse.
                    peer = address
                stream.sendall(HEADER.pack(VOICE, len(packet)) + packet)
        if game in ready:
            data = game.recv(CHUNK)
            if not data:
                return
            stream.sendall(HEADER.pack(GAME, len(data)) + data)


def plain(game, stream, stop):
    """Chemin historique pour un invité sans vocal, sans encapsulation."""
    while not stop.is_set():
        for source in select.select([game, stream], [], [], .25)[0]:
            data = source.recv(65536)
            if not data:
                return
            (game if source is stream else stream).sendall(data)


@contextmanager
def host_address(game_port):
    """VoxLink compose uniquement cette adresse locale, le jeu conserve son port LAN."""
    stop = threading.Event()
    slots = threading.BoundedSemaphore(16)

    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            if not slots.acquire(blocking=False):
                return
            try:
                stream = self.request
                stream.settimeout(8)
                stream.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                first = stream.recv(1)
                if not first:  # Sonde de disponibilité VoxLink.
                    return
                framed = first == MAGIC[:1]
                if framed and _receive(stream, len(MAGIC) - 1) != MAGIC[1:]:
                    return
                with socket.create_connection((LOCAL, game_port), timeout=5) as game:
                    game.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    if not framed:
                        game.sendall(first)
                        plain(game, stream, stop)
                        return
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
                        udp.connect((LOCAL, PORT))
                        relay(game, stream, udp, stop, guest=False)
            except OSError:
                return
            finally:
                slots.release()

    with socketserver.ThreadingTCPServer((LOCAL, 0), Handler) as server:
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, args=(.1,), daemon=True)
        thread.start()
        try:
            yield server.server_address[1]
        finally:
            stop.set()
            server.shutdown()
            thread.join()
