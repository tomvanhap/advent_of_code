from collections import deque
import heapq
from pathlib import Path

EXAMPLE = """
Room "T":
92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":
t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":
92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":
92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

SIDES = ("N", "E", "S", "W")


def _parse_rooms(data: str) -> dict[str, tuple[list[str], list[str]]]:
    """Parse room definitions into {name: (recursive_grid, mundane_grid)}."""
    lines = [line.strip() for line in data.splitlines() if line.strip()]
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    i = 0
    while i < len(lines):
        header = lines[i]
        if not header.startswith('Room "'):
            raise ValueError(f"Unexpected line: {header}")
        name = header.split('"')[1]
        n = len(lines[i + 1])
        rec = lines[i + 1 : i + 1 + n]
        mun = lines[i + 1 + n : i + 1 + 2 * n]
        rooms[name] = (rec, mun)
        i += 1 + 2 * n
    return rooms


def _mundane_dists(mun: list[str]) -> dict[tuple[str, str], int]:
    """Compute shortest-path distances between N, E, S, W doorways in a mundane room."""
    n = len(mun)
    mid = n // 2
    ports = {
        "N": (0, mid),
        "E": (mid, n - 1),
        "S": (n - 1, mid),
        "W": (mid, 0),
    }
    for side, (r, c) in ports.items():
        if mun[r][c] != ".":
            raise ValueError(f"Expected doorway at {side} ({r}, {c})")

    dists: dict[tuple[str, str], int] = {}
    for p1, start in ports.items():
        q = deque([(start[0], start[1], 0)])
        seen = {start: 0}
        while q:
            r, c, d = q.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in seen:
                    seen[(nr, nc)] = d + 1
                    q.append((nr, nc, d + 1))
        for p2, end in ports.items():
            if p1 != p2 and end in seen:
                dists[(p1, p2)] = seen[end]
    return dists


def _verify_only_mid_boundary_ports_connected(
    rec: list[str], sub_dists: dict[str, dict[tuple[str, str], int]]
) -> None:
    """Verify via BFS that no non-middle boundary port can reach another boundary port."""
    n = len(rec)
    mid = n // 2
    bports = (
        [(0, c, "N") for c in range(n)]
        + [(n - 1, c, "S") for c in range(n)]
        + [(r, 0, "W") for r in range(n)]
        + [(r, n - 1, "E") for r in range(n)]
    )
    bport_set = set(bports)
    visited: set[tuple[int, int, str]] = set()

    for start in bports:
        if start in visited:
            continue
        comp: list[tuple[int, int, str]] = []
        q = deque([start])
        visited.add(start)
        while q:
            r, c, s = q.popleft()
            node = (r, c, s)
            if node in bport_set:
                comp.append(node)
            sub = rec[r][c]
            for (s1, s2), _ in sub_dists[sub].items():
                if s1 == s:
                    nxt = (r, c, s2)
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append(nxt)
            if s == "N" and r > 0:
                nxt = (r - 1, c, "S")
            elif s == "S" and r < n - 1:
                nxt = (r + 1, c, "N")
            elif s == "W" and c > 0:
                nxt = (r, c - 1, "E")
            elif s == "E" and c < n - 1:
                nxt = (r, c + 1, "W")
            else:
                nxt = None
            if nxt is not None and nxt not in visited:
                visited.add(nxt)
                q.append(nxt)

        if len(comp) > 1:
            for r, c, s in comp:
                idx = c if s in ("N", "S") else r
                if idx != mid:
                    raise RuntimeError(
                        f"Non-middle boundary port {(r, c, s)} connected to other boundary ports: {comp}"
                    )


def _expand_room_dists(
    rec: list[str], sub_dists: dict[str, dict[tuple[str, str], int]]
) -> dict[tuple[str, str], int]:
    """Compute shortest-path distances between the 4 middle boundary ports of a recursive room."""
    _verify_only_mid_boundary_ports_connected(rec, sub_dists)
    n = len(rec)
    mid = n // 2
    mid_ports = {
        "N": (0, mid, "N"),
        "E": (mid, n - 1, "E"),
        "S": (n - 1, mid, "S"),
        "W": (mid, 0, "W"),
    }
    out: dict[tuple[str, str], int] = {}
    for s1, start in mid_ports.items():
        dist = {start: 0}
        pq = [(0, start)]
        while pq:
            d, (r, c, s) = heapq.heappop(pq)
            if d > dist[(r, c, s)]:
                continue
            sub = rec[r][c]
            for (u, v), w in sub_dists[sub].items():
                if u == s:
                    nxt = (r, c, v)
                    nd = d + w
                    if nd < dist.get(nxt, 10**30):
                        dist[nxt] = nd
                        heapq.heappush(pq, (nd, nxt))
            if s == "N" and r > 0:
                nxt = (r - 1, c, "S")
            elif s == "S" and r < n - 1:
                nxt = (r + 1, c, "N")
            elif s == "W" and c > 0:
                nxt = (r, c - 1, "E")
            elif s == "E" and c < n - 1:
                nxt = (r, c + 1, "W")
            else:
                nxt = None
            if nxt is not None:
                nd = d + 1
                if nd < dist.get(nxt, 10**30):
                    dist[nxt] = nd
                    heapq.heappush(pq, (nd, nxt))
        for s2, end in mid_ports.items():
            if s1 != s2 and end in dist:
                out[(s1, s2)] = dist[end]
    return out


def _solve_with_expansions(data: str, expansions: int) -> int:
    """Return fewest steps from leftmost column to rightmost column after `expansions` recursive expansions."""
    rooms = _parse_rooms(data)
    dists = {name: _mundane_dists(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        dists = {name: _expand_room_dists(rec, dists) for name, (rec, _) in rooms.items()}
    return dists["T"][("W", "E")]


def solve_part1(data: str) -> int:
    """Solve Part 1 for the given puzzle input."""
    return _solve_with_expansions(data, 8)


def solve_part2(data: str) -> int:
    """Solve Part 2 for the given puzzle input."""
    raise NotImplementedError


def _run_tests() -> None:
    assert _solve_with_expansions(EXAMPLE, 0) == 40
    assert _solve_with_expansions(EXAMPLE, 8) == 19472200


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    try:
        print(f"Part 2: {solve_part2(puzzle_input)}")
    except NotImplementedError:
        print("Part 2: N/A")
