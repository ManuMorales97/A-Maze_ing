"""Uso: python3 check_maze.py config.txt  (ejecutar tras a_maze_ing.py)."""
import sys
from collections import deque

# letra: (bit propio, dx, dy, bit del vecino)
DIRS = {"N": (1, 0, -1, 4), "E": (2, 1, 0, 8),
        "S": (4, 0, 1, 1), "W": (8, -1, 0, 2)}


def main(cfg_file: str) -> None:
    cfg = {}
    with open(cfg_file) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                cfg[key.strip()] = value.strip()
    w, h = int(cfg["WIDTH"]), int(cfg["HEIGHT"])
    perfect = cfg.get("PERFECT", "False").lower() == "true"
    with open(cfg["OUTPUT_FILE"], newline="") as f:
        text = f.read()
    errors = []
    if "\r" in text or not text.endswith("\n"):
        errors.append("Las líneas deben acabar en \\n")
    lines = text.split("\n")
    if (len(lines) < h + 4 or lines[h] != ""
            or any(len(row) != w for row in lines[:h])):
        sys.exit("KO: formato o dimensiones incorrectas")
    g = [[int(c, 16) for c in row] for row in lines[:h]]
    entry = tuple(map(int, lines[h + 1].split(",")))
    exit_ = tuple(map(int, lines[h + 2].split(",")))
    path = lines[h + 3]
    for name, pos, key in (("ENTRY", entry, "ENTRY"),
                           ("EXIT", exit_, "EXIT")):
        if pos != tuple(map(int, cfg[key].split(","))):
            errors.append(f"{name} no coincide con la configuración")
        if not (0 <= pos[0] < w and 0 <= pos[1] < h):
            sys.exit(f"KO: {name} fuera del laberinto")
    if entry == exit_:
        errors.append("ENTRY y EXIT son iguales")

    edges = 0
    incoherent = borders = 0
    for y in range(h):
        for x in range(w):
            for bit, dx, dy, opposite in DIRS.values():
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    borders += not g[y][x] & bit
                elif bool(g[y][x] & bit) != bool(g[ny][nx] & opposite):
                    incoherent += 1
                elif not g[y][x] & bit:
                    edges += 1
    edges //= 2
    if borders:
        errors.append(f"{borders} paredes exteriores abiertas")
    if incoherent:
        sys.exit(f"KO: {incoherent // 2} paredes incoherentes")

    dist = {entry: 0}
    queue = deque([entry])
    while queue:
        x, y = queue.popleft()
        for bit, dx, dy, _ in DIRS.values():
            nxt = (x + dx, y + dy)
            if (not g[y][x] & bit and 0 <= nxt[0] < w
                    and 0 <= nxt[1] < h and nxt not in dist):
                dist[nxt] = dist[(x, y)] + 1
                queue.append(nxt)
    cells = sum(v != 15 for row in g for v in row)
    if len(dist) != cells:
        errors.append(f"{cells - len(dist)} celdas inaccesibles")

    x, y = entry
    for step in path:
        if step not in DIRS or g[y][x] & DIRS[step][0]:
            errors.append("El camino usa una letra inválida o cruza pared")
            break
        x, y = x + DIRS[step][1], y + DIRS[step][2]
        if not (0 <= x < w and 0 <= y < h):
            errors.append("El camino se sale del laberinto")
            break
    else:
        if (x, y) != exit_:
            errors.append("El camino no llega a EXIT")
        elif len(path) != dist.get(exit_):
            errors.append(f"Camino no mínimo: {len(path)} pasos, "
                          f"mínimo {dist.get(exit_)}")

    # Zona 3x3 abierta: ninguna de sus 12 paredes interiores cerrada
    for y in range(h - 2):
        for x in range(w - 2):
            if (all(not g[y + j][x + i] & 2
                    for j in range(3) for i in range(2))
                    and all(not g[y + j][x + i] & 4
                            for j in range(2) for i in range(3))):
                errors.append(f"Zona abierta 3x3 en ({x},{y})")

    loops = edges - len(dist) + 1
    dead = sum(bin(v).count("1") == 3 for row in g for v in row)
    if perfect:
        if loops:
            errors.append(f"PERFECT=True pero hay {loops} bucles")
    else:
        if loops < 2:
            errors.append("PERFECT=False necesita al menos 2 bucles")
        for x, y in ((0, 0), (w - 1, 0), (0, h - 1),
                     (w - 1, h - 1), (w // 2, h // 2)):
            if g[y][x] == 15:
                errors.append(f"Esquina o centro cerrado: ({x},{y})")

    print(f"Celdas cerradas (deben ser el '42'): {w * h - cells}")
    print(f"Bucles: {loops} | Callejones sin salida: {dead}")
    print("\n".join(f"KO: {e}" for e in errors) or "OK: todo correcto")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except (IndexError, KeyError, ValueError, OSError) as error:
        sys.exit(f"KO: no se pudo leer ({error!r})")