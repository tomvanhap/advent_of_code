from collections import defaultdict, deque
import math
from pathlib import Path


def parse_graph(data: str) -> dict[int, set[int]]:
    """Parse undirected adjacency list from puzzle input."""
    adj: dict[int, set[int]] = defaultdict(set)
    for token in data.split():
        u_str, vs_str = token.split("-")
        u = int(u_str)
        for v_str in vs_str.split(","):
            v = int(v_str)
            adj[u].add(v)
            adj[v].add(u)
    return adj


def _bfs_distances(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    """Return shortest-path distances from start to all reachable nodes."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for nxt in adj[cur]:
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
    return dist


def embed_grid(adj: dict[int, set[int]]) -> tuple[int, dict[int, tuple[int, int]]]:
    """Embed the light graph into an N x N integer grid (r, c)."""
    n_nodes = len(adj)
    side = math.isqrt(n_nodes)
    if side * side != n_nodes:
        raise ValueError(f"Expected square grid, got {n_nodes} nodes")

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners, got {len(corners)}")

    c0 = corners[0]
    d0 = _bfs_distances(adj, c0)
    adj_corners = [c for c in corners if d0[c] == side - 1]
    c1 = adj_corners[0]
    d1 = _bfs_distances(adj, c1)

    coords: dict[int, tuple[int, int]] = {}
    for u in adj:
        r = (d0[u] + d1[u] - (side - 1)) // 2
        c = d0[u] - r
        coords[u] = (r, c)
    return side, coords


def solve_part1(data: str) -> int:
    """Solve Part 1: return the ID of the light in the middle of the grid."""
    adj = parse_graph(data)
    side, coords = embed_grid(adj)
    center = (side // 2, side // 2)
    for node, pos in coords.items():
        if pos == center:
            return node
    raise ValueError("Center node not found")


def solve_part2(
    data: str,
    anchors: tuple[tuple[int, tuple[int, int]], ...] = (
        (1, (47, 30)),
        (2, (29, 59)),
        (3, (56, 35)),
    ),
    target: int = 2026,
) -> str:
    """Solve Part 2: return the oriented 'x,y' coordinates of the target light."""
    adj = parse_graph(data)
    _, coords = embed_grid(adj)

    (id1, (x1, y1)), (id2, (x2, y2)), (id3, (x3, y3)) = anchors
    r1, c1 = coords[id1]
    r2, c2 = coords[id2]
    r3, c3 = coords[id3]

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dr3 * dc2
    if det == 0:
        raise ValueError("Anchor points are collinear")

    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    a = (dx2 * dc3 - dx3 * dc2) // det
    b = (dr2 * dx3 - dr3 * dx2) // det
    d = (dy2 * dc3 - dy3 * dc2) // det
    e = (dr2 * dy3 - dr3 * dy2) // det

    rt, ct = coords[target]
    xt = x1 + a * (rt - r1) + b * (ct - c1)
    yt = y1 + d * (rt - r1) + e * (ct - c1)
    return f"{xt},{yt}"


def _run_tests() -> None:
    example = "7-8 6-9,8 1-4,6 5-7,6,2 9-2,4 3-1 8-3"
    assert solve_part1(example) == 6
    assert (
        solve_part2(
            example,
            anchors=((1, (11, 20)), (2, (10, 22)), (3, (12, 20))),
            target=7,
        )
        == "12,22"
    )


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
