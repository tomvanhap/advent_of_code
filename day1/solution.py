from collections import Counter
from math import prod
from pathlib import Path


def parse_ids(text: str) -> list[int]:
    """Parse newline-separated integer IDs from puzzle input."""
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    """Multiply the 3 most common IDs."""
    counts = Counter(ids)
    return prod(item_id for item_id, _ in counts.most_common(3))


def solve_part2(ids: list[int]) -> int:
    """Multiply the 3 least common IDs."""
    counts = Counter(ids)
    return prod(item_id for item_id, _ in counts.most_common()[-3:])


def _run_tests() -> None:
    example = [
        57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76
    ]
    assert solve_part1(example) == 186276
    assert solve_part2(example) == 193050


if __name__ == "__main__":
    _run_tests()
    ids = parse_ids(Path(__file__).with_name("input.txt").read_text(encoding="utf-8"))
    print(f"Part 1: {solve_part1(ids)}")
    print(f"Part 2: {solve_part2(ids)}")
