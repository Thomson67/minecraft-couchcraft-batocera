"""QR Microsoft hors ligne, version 3-M (29 modules et une marge de 4)."""

# Aucun code utilisateur, paramètre de requête ou jeton dans le QR.
_URLS = (
    "https://www.microsoft.com/link",
    "https://microsoft.com/devicelogin",
    "https://www.microsoft.com/devicelogin",
)


def _mul(a, b):
    """Multiplication du code Reed-Solomon QR dans GF(256)."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a = (a << 1) ^ (0x11D if a & 128 else 0)
    return result


def _bits(url):
    # Mode octets, longueur sur 8 bits, puis terminaison et remplissage.
    data = bytes.fromhex(f"4{len(url):02x}{url.encode('ascii').hex()}0")
    data = (data + b"\xec\x11" * 22)[:44]
    # Un seul bloc de 44 octets de données et 26 de correction.
    generator = [1]
    root = 1
    for _ in range(26):
        generator.append(0)
        for i in range(len(generator) - 1, 0, -1):
            generator[i] ^= _mul(generator[i - 1], root)
        root = _mul(root, 2)
    work = bytearray(data) + bytearray(26)
    for i in range(44):
        factor = work[i]
        for j, coefficient in enumerate(generator):
            work[i + j] ^= _mul(factor, coefficient)
    return "".join(f"{n:08b}" for n in data + work[44:]) + "0000000"


def matrix(url: str) -> list[list[bool]]:
    """Renvoie 37 × 37 modules, ligne par ligne, True pour le noir."""
    if not isinstance(url, str) or url not in _URLS:
        raise ValueError("Adresse de connexion Microsoft inattendue.")
    grid = [[None] * 29 for _ in range(29)]
    for i in range(29):
        grid[6][i] = grid[i][6] = i % 2 == 0
    # Trois repères de position avec séparateurs et un repère d'alignement.
    for cx, cy, radius in ((3, 3, 4), (25, 3, 4), (3, 25, 4), (22, 22, 2)):
        for y in range(max(0, cy - radius), min(29, cy + radius + 1)):
            for x in range(max(0, cx - radius), min(29, cx + radius + 1)):
                d = max(abs(x - cx), abs(y - cy))
                grid[y][x] = d in (0, 1, 3) if radius == 4 else d != 1

    # Deux copies du format M, masque 0. La ligne et la colonne 6 sont réservées.
    for i, bit in enumerate("101010000010010"[::-1]):
        if i < 8:
            grid[i + (i >= 6)][8] = grid[8][28 - i] = bit == "1"
        else:
            grid[8][7 if i == 8 else 14 - i] = grid[14 + i][8] = bit == "1"
    grid[21][8] = True

    bits = iter(_bits(url))
    for pair, right in enumerate((*range(28, 6, -2), 5, 3, 1)):
        for y in range(29) if pair % 2 else range(28, -1, -1):
            for x in (right, right - 1):
                if grid[y][x] is None:
                    grid[y][x] = (next(bits) == "1") ^ ((x + y) % 2 == 0)
    quiet = [False] * 4
    return [quiet + row + quiet for row in [[False] * 29] * 4 + grid + [[False] * 29] * 4]
