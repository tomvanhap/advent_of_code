from collections import Counter
from math import prod
from pathlib import Path


def parse_ids(text: str) -> list[int]:
    """Parse newline-separated integer IDs from puzzle input."""
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def multiply_top_k_common(ids: list[int], k: int = 3, *, least: bool = False) -> int:
    """Multiply the k most common (or least common when least=True) IDs."""
    counts = Counter(ids)
    ranked = counts.most_common()
    selected = ranked[-k:] if least else ranked[:k]
    return prod(item_id for item_id, _ in selected)


def solve(input_path: Path) -> tuple[int, int]:
    """Compute Part 1 and Part 2 answers from the given input file."""
    ids = parse_ids(input_path.read_text(encoding="utf-8"))
    part1 = multiply_top_k_common(ids, k=3, least=False)
    part2 = multiply_top_k_common(ids, k=3, least=True)
    return part1, part2


def _run_tests() -> None:
    example = [
        57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76
    ]
    assert multiply_top_k_common(example, k=3, least=False) == 186276
    assert multiply_top_k_common(example, k=3, least=True) == 193050


if __name__ == "__main__":
    _run_tests()
    default_input = Path(__file__).with_name("input.txt")
    p1, p2 = solve(default_input)
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")
