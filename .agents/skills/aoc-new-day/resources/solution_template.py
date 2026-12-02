from pathlib import Path


def solve_part1(data: str) -> int:
    """Solve Part 1 for the given puzzle input."""
    raise NotImplementedError


def solve_part2(data: str) -> int:
    """Solve Part 2 for the given puzzle input."""
    raise NotImplementedError


def _run_tests() -> None:
    # Add example assertions from the puzzle description here.
    pass


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
