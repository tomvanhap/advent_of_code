from pathlib import Path


def solve_part1(data: str) -> int:
    """Count grid-aligned squares with trees (#) at all four corners."""
    grid = [line.strip() for line in data.splitlines() if line.strip()]
    rows = len(grid)
    tree_rows = [{c for c, ch in enumerate(row) if ch == "#"} for row in grid]

    count = 0
    for r in range(rows):
        row_cols = sorted(tree_rows[r])
        for i, c1 in enumerate(row_cols):
            for c2 in row_cols[i + 1 :]:
                r2 = r + (c2 - c1)
                if r2 < rows and c1 in tree_rows[r2] and c2 in tree_rows[r2]:
                    count += 1
    return count


def solve_part2(data: str) -> int:
    """Count squares at any rotation with trees (#) at all four corners."""
    grid = [line.strip() for line in data.splitlines() if line.strip()]
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    tree_set = set(trees)

    count = 0
    for i, (r1, c1) in enumerate(trees):
        for r2, c2 in trees[i + 1 :]:
            # Restrict to the unique edge per square with dr >= 0 and dc > 0.
            dc = c2 - c1
            if dc <= 0:
                continue
            dr = r2 - r1
            if (r2 + dc, c2 - dr) in tree_set and (r1 + dc, c1 - dr) in tree_set:
                count += 1
    return count


def _run_tests() -> None:
    ex5 = "\n".join(
        [
            "#.#.#",
            ".....",
            "#.#.#",
            ".....",
            "#.#.#",
        ]
    )
    assert solve_part1(ex5) == 5

    ex30 = "\n".join(["#####"] * 5)
    assert solve_part1(ex30) == 30

    p2_ex1_a = "\n".join(
        [
            ".#...",
            "....#",
            ".....",
            "#....",
            "...#.",
        ]
    )
    assert solve_part2(p2_ex1_a) == 1

    p2_ex1_b = "\n".join(
        [
            "..#..",
            ".....",
            "#...#",
            ".....",
            "..#..",
        ]
    )
    assert solve_part2(p2_ex1_b) == 1

    p2_ex1_c = "\n".join(
        [
            "....#..",
            ".......",
            "#......",
            ".......",
            "......#",
            ".......",
            "..#....",
        ]
    )
    assert solve_part2(p2_ex1_c) == 1

    p2_ex6_a = "\n".join(
        [
            "#..#..#",
            ".......",
            ".......",
            "#..#..#",
            ".......",
            ".......",
            "#..#..#",
        ]
    )
    assert solve_part2(p2_ex6_a) == 6

    p2_ex6_b = "\n".join(
        [
            "..#....",
            "....#..",
            ".#....#",
            "...#...",
            "#....#.",
            "..#....",
            "....#..",
        ]
    )
    assert solve_part2(p2_ex6_b) == 6

    p2_ex5 = "\n".join(
        [
            "#.###",
            ".##.#",
            "##.##",
            ".#.#.",
            ".##.#",
        ]
    )
    assert solve_part2(p2_ex5) == 5

    p2_ex196 = "\n".join(["#######"] * 7)
    assert solve_part2(p2_ex196) == 196


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
