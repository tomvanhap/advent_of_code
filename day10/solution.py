from collections import deque
import heapq
from pathlib import Path

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _shortest_path(grid: list[str], start: tuple[int, int], goal: tuple[int, int]) -> int:
    """Return shortest path length between start and goal avoiding '#' tiles."""
    rows, cols = len(grid), len(grid[0])
    queue = deque([(start[0], start[1], 0)])
    visited = {start}
    while queue:
        r, c, dist = queue.popleft()
        if (r, c) == goal:
            return dist
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc, dist + 1))
    raise ValueError(f"No path from {start} to {goal}")


def _joint_shortest_moves(
    grid: list[str],
    robots: tuple[tuple[int, int], ...],
    shelters: frozenset[tuple[int, int]],
) -> int:
    """Return minimum single-robot moves to place all robots on distinct shelters."""
    rows, cols = len(grid), len(grid[0])
    initial = tuple(sorted(robots))
    queue = deque([(initial, 0)])
    visited = {initial}
    while queue:
        state, dist = queue.popleft()
        if all(pos in shelters for pos in state):
            return dist
        occupied = set(state)
        for i, (r, c) in enumerate(state):
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] != "#"
                    and (nr, nc) not in occupied
                ):
                    nxt = tuple(sorted(state[:i] + ((nr, nc),) + state[i + 1 :]))
                    if nxt not in visited:
                        visited.add(nxt)
                        queue.append((nxt, dist + 1))
    raise ValueError("No valid shelter assignment found")


def _min_region_instructions(grid: list[str]) -> int:
    """Compute minimum instructions for all robots in one region to reach shelters."""
    rows, cols = len(grid), len(grid[0])
    visited: set[tuple[int, int]] = set()
    total_moves = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#" or (r, c) in visited:
                continue
            queue = deque([(r, c)])
            visited.add((r, c))
            robots: list[tuple[int, int]] = []
            shelters: list[tuple[int, int]] = []
            while queue:
                cr, cc = queue.popleft()
                if grid[cr][cc] == "@":
                    robots.append((cr, cc))
                elif grid[cr][cc] == "S":
                    shelters.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid[nr][nc] != "#"
                        and (nr, nc) not in visited
                    ):
                        visited.add((nr, nc))
                        queue.append((nr, nc))

            if len(robots) == 1 and len(shelters) == 1:
                total_moves += _shortest_path(grid, robots[0], shelters[0])
            elif robots:
                total_moves += _joint_shortest_moves(grid, tuple(robots), frozenset(shelters))

    return total_moves


def solve_part1(data: str) -> int:
    """Solve Part 1 for the given puzzle input."""
    regions = [block.splitlines() for block in data.strip().split("\n\n") if block.strip()]
    product = 1
    for grid in regions:
        product *= _min_region_instructions(grid)
    return product


def _extract_isolated_components(
    grid: list[str],
) -> list[tuple[int, list[list[int]], list[list[list[int]]], int, int]]:
    """Extract per-robot components as (size, forward_trans, reverse_trans, start, goal)."""
    rows, cols = len(grid), len(grid[0])
    visited: set[tuple[int, int]] = set()
    components = []

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#" or (r, c) in visited:
                continue
            queue = deque([(r, c)])
            visited.add((r, c))
            cells: list[tuple[int, int]] = []
            robots: list[tuple[int, int]] = []
            shelters: list[tuple[int, int]] = []
            while queue:
                cr, cc = queue.popleft()
                cells.append((cr, cc))
                if grid[cr][cc] == "@":
                    robots.append((cr, cc))
                elif grid[cr][cc] == "S":
                    shelters.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid[nr][nc] != "#"
                        and (nr, nc) not in visited
                    ):
                        visited.add((nr, nc))
                        queue.append((nr, nc))

            if len(robots) != 1 or len(shelters) != 1:
                raise ValueError("Broadcast mode expects one robot and one shelter per component")

            idx_map = {cell: i for i, cell in enumerate(cells)}
            n = len(cells)
            trans = [[i] * 4 for i in range(n)]
            rev: list[list[list[int]]] = [[[] for _ in range(4)] for _ in range(n)]
            for i, (cr, cc) in enumerate(cells):
                for d, (dr, dc) in enumerate(DIRS):
                    nr, nc = cr + dr, cc + dc
                    nxt = idx_map[(nr, nc)] if (nr, nc) in idx_map else i
                    trans[i][d] = nxt
                    rev[nxt][d].append(i)
            components.append((n, trans, rev, idx_map[robots[0]], idx_map[shelters[0]]))

    return components


def _single_dists(n: int, rev: list[list[list[int]]], goal: int) -> list[int]:
    dist = [-1] * n
    dist[goal] = 0
    queue = deque([goal])
    while queue:
        u = queue.popleft()
        nd = dist[u] + 1
        for d in range(4):
            for pu in rev[u][d]:
                if dist[pu] == -1:
                    dist[pu] = nd
                    queue.append(pu)
    return dist


def _pair_dists(
    c1: tuple[int, list[list[int]], list[list[list[int]]], int, int],
    c2: tuple[int, list[list[int]], list[list[list[int]]], int, int],
) -> list[list[int]]:
    n1, _, rev1, _, s1 = c1
    n2, _, rev2, _, s2 = c2
    dist = [[-1] * n2 for _ in range(n1)]
    dist[s1][s2] = 0
    queue = deque([(s1, s2)])
    while queue:
        u, v = queue.popleft()
        nd = dist[u][v] + 1
        for d in range(4):
            for pu in rev1[u][d]:
                for pv in rev2[v][d]:
                    if dist[pu][pv] == -1:
                        dist[pu][pv] = nd
                        queue.append((pu, pv))
    return dist


def _min_broadcast_instructions(grid: list[str]) -> int:
    """Compute minimum broadcast instructions to place all robots in shelters."""
    comps = _extract_isolated_components(grid)
    k = len(comps)
    if k == 0:
        return 0
    if k == 1:
        n, _, rev, start, goal = comps[0]
        return _single_dists(n, rev, goal)[start]

    use_pairs = max(c[0] for c in comps) <= 200
    if use_pairs:
        pair_tables = [
            (i, j, _pair_dists(comps[i], comps[j]))
            for i in range(k)
            for j in range(i + 1, k)
        ]

        def heuristic(state: tuple[int, ...]) -> int:
            return max(pd[state[i]][state[j]] for i, j, pd in pair_tables)
    else:
        single_tables = [_single_dists(c[0], c[2], c[4]) for c in comps]

        def heuristic(state: tuple[int, ...]) -> int:
            return max(single_tables[i][state[i]] for i in range(k))

    start_state = tuple(c[3] for c in comps)
    goal_state = tuple(c[4] for c in comps)
    trans_list = [c[1] for c in comps]

    pq: list[tuple[int, int, tuple[int, ...]]] = [(heuristic(start_state), 0, start_state)]
    best = {start_state: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if state == goal_state:
            return g
        if g > best.get(state, 10**9):
            continue
        ng = g + 1
        for d in range(4):
            nxt = tuple(trans_list[i][state[i]][d] for i in range(k))
            if ng < best.get(nxt, 10**9):
                best[nxt] = ng
                heapq.heappush(pq, (ng + heuristic(nxt), ng, nxt))

    raise ValueError("No valid broadcast sequence found")


def solve_part2(data: str) -> int:
    """Solve Part 2 for the given puzzle input."""
    regions = [block.splitlines() for block in data.strip().split("\n\n") if block.strip()]
    product = 1
    for grid in regions:
        product *= _min_broadcast_instructions(grid)
    return product


def _run_tests() -> None:
    example = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""
    regions = [block.splitlines() for block in example.split("\n\n")]
    assert _min_region_instructions(regions[0]) == 28
    assert _min_region_instructions(regions[1]) == 36
    assert _min_region_instructions(regions[2]) == 48
    assert solve_part1(example) == 48384

    assert _min_broadcast_instructions(regions[0]) == 21
    assert _min_broadcast_instructions(regions[1]) == 16
    assert _min_broadcast_instructions(regions[2]) == 34
    assert solve_part2(example) == 11424


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
