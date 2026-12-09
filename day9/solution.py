from collections import deque
from pathlib import Path

DIRS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L"}

SHAPE_DIRS = {
    "|": frozenset(["U", "D"]),
    "-": frozenset(["L", "R"]),
    "F": frozenset(["D", "R"]),
    "7": frozenset(["D", "L"]),
    "L": frozenset(["U", "R"]),
    "J": frozenset(["U", "L"]),
}
DIRS_TO_SHAPE = {v: k for k, v in SHAPE_DIRS.items()}

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def _parse_grid(data: str) -> list[list[str]]:
    return [list(line) for line in data.strip().splitlines() if line]


def _print_time(grid: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                total += BASE_TIME[ch] * (1 + r + 1000 * c)
    return total


def _cell_constraints(
    grid: list[list[str]], r: int, c: int
) -> tuple[set[str], set[str]]:
    rows, cols = len(grid), len(grid[0])
    must: set[str] = set()
    possible: set[str] = set()
    for d, (dr, dc) in DIRS.items():
        nr, nc = r + dr, c + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            continue
        nb = grid[nr][nc]
        if nb == "#":
            continue
        if nb == ".":
            possible.add(d)
        elif OPP[d] in SHAPE_DIRS[nb]:
            must.add(d)
            possible.add(d)
    return must, possible


def _propagate(grid: list[list[str]]) -> bool:
    """Propagate local degree-2 constraints; return False on contradiction."""
    rows, cols = len(grid), len(grid[0])
    q = deque((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == ".")
    inq = set(q)

    while q:
        r, c = q.popleft()
        inq.discard((r, c))
        if grid[r][c] != ".":
            continue
        must, possible = _cell_constraints(grid, r, c)
        if len(possible) < 2 or len(must) > 2:
            return False
        new_shape = None
        if len(must) == 2:
            new_shape = DIRS_TO_SHAPE[frozenset(must)]
        elif len(possible) == 2:
            new_shape = DIRS_TO_SHAPE[frozenset(possible)]
        if new_shape is not None:
            grid[r][c] = new_shape
            for dr, dc in DIRS.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in inq:
                    q.append((nr, nc))
                    inq.add((nr, nc))

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch in SHAPE_DIRS:
                for d in SHAPE_DIRS[ch]:
                    dr, dc = DIRS[d]
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
                        return False
                    if grid[nr][nc] != "." and OPP[d] not in SHAPE_DIRS[grid[nr][nc]]:
                        return False
    return True


def _has_premature_loop(grid: list[list[str]], total_trace_cells: int) -> bool:
    """Return True if any closed loop of known traces excludes other trace cells."""
    rows, cols = len(grid), len(grid[0])
    vis = [[False] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] not in SHAPE_DIRS or vis[r][c]:
                continue
            comp_size = 0
            is_closed = True
            dq = deque([(r, c)])
            vis[r][c] = True
            while dq:
                cr, cc = dq.popleft()
                comp_size += 1
                ch = grid[cr][cc]
                if ch == ".":
                    is_closed = False
                    for d, (dr, dc) in DIRS.items():
                        nr, nc = cr + dr, cc + dc
                        if (
                            0 <= nr < rows
                            and 0 <= nc < cols
                            and grid[nr][nc] in SHAPE_DIRS
                            and OPP[d] in SHAPE_DIRS[grid[nr][nc]]
                            and not vis[nr][nc]
                        ):
                            vis[nr][nc] = True
                            dq.append((nr, nc))
                else:
                    for d in SHAPE_DIRS[ch]:
                        dr, dc = DIRS[d]
                        nr, nc = cr + dr, cc + dc
                        if not vis[nr][nc]:
                            vis[nr][nc] = True
                            dq.append((nr, nc))
            if is_closed and comp_size < total_trace_cells:
                return True
    return False


def solve_part1(data: str) -> int:
    """Solve Part 1 for the given puzzle input."""
    grid = _parse_grid(data)
    if not _propagate(grid):
        raise ValueError("Contradiction during constraint propagation")
    return _print_time(grid)


def solve_part2(data: str) -> int:
    """Solve Part 2 for the given puzzle input."""
    grid = _parse_grid(data)
    rows, cols = len(grid), len(grid[0])
    total_trace_cells = sum(
        1 for r in range(rows) for c in range(cols) if grid[r][c] != "#"
    )

    if not _propagate(grid) or _has_premature_loop(grid, total_trace_cells):
        raise ValueError("Initial grid cannot form a single closed loop")

    def backtrack(g: list[list[str]]) -> list[list[str]] | None:
        best: tuple[int, int] | None = None
        best_cands: list[str] | None = None
        for r in range(rows):
            for c in range(cols):
                if g[r][c] == ".":
                    must, possible = _cell_constraints(g, r, c)
                    cands = [
                        s
                        for s, sdirs in SHAPE_DIRS.items()
                        if must.issubset(sdirs) and sdirs.issubset(possible)
                    ]
                    if not cands:
                        return None
                    if best_cands is None or len(cands) < len(best_cands):
                        best = (r, c)
                        best_cands = cands
                        if len(best_cands) == 1:
                            break
            if best_cands is not None and len(best_cands) == 1:
                break

        if best is None:
            return g

        r, c = best
        assert best_cands is not None
        for s in best_cands:
            g_copy = [row[:] for row in g]
            g_copy[r][c] = s
            if _propagate(g_copy) and not _has_premature_loop(
                g_copy, total_trace_cells
            ):
                res = backtrack(g_copy)
                if res is not None:
                    return res
        return None

    sol = backtrack(grid)
    if sol is None:
        raise ValueError("No single closed loop solution found")
    return _print_time(sol)


def _run_tests() -> None:
    ex1 = "\n".join(
        "...#.. ...... F...F. L..7.. ...... ...#..".split()
    )
    assert solve_part1(ex1) == 290521
    assert solve_part2(ex1) == 662985

    ex2 = "\n".join("F-7 |#| L-J".split())
    assert solve_part1(ex2) == 50104

    ex3 = "\n".join(
        ".......... .|.F..|... ..|....-.. ...L.F-..J L...#...-. .....-...| ..7#L..|.. |......... ..||..-.-. ..........".split()
    )
    assert solve_part1(ex3) == 1853455
    assert solve_part2(ex3) == 2663193


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
