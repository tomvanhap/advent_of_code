from collections.abc import Callable
from pathlib import Path
import re

ButtonOp = Callable[[int], int]


def _parse_button(token: str) -> ButtonOp:
    """Parse a single microwave button token into a state transition function."""
    inner = token.strip()[1:-1]
    if inner == "oct":
        return lambda x: int(format(x, "o"))
    if inner == "bksp":
        return lambda x: x // 10
    if inner.startswith("*"):
        factor = int(inner[1:])
        return lambda x, f=factor: x * f
    if inner.startswith("/"):
        divisor = int(inner[1:])
        return lambda x, d=divisor: x // d
    if "->" in inner:
        src, dst = inner.split("->", 1)
        return lambda x, s=src, d=dst: int(str(x).replace(s, d))
    if inner.isdigit():
        return lambda x, digits=inner: int(f"{x}{digits}")
    raise ValueError(f"Unknown button token: {token!r}")


def _parse_buttons(data: str) -> list[ButtonOp]:
    """Extract all bracketed button tokens from the puzzle input."""
    tokens = re.findall(r"\[[^\]]+\]", data)
    return [_parse_button(token) for token in tokens]


def _reachable_sum(
    data: str,
    max_presses: int | None = None,
    max_value: int | None = None,
) -> int:
    """Return the sum of distinct values reachable from 0 within press/value limits."""
    ops = _parse_buttons(data)
    reachable = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for op in ops:
                nxt = op(val)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in reachable:
                    reachable.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        presses += 1
    return sum(reachable)


def solve_part1(data: str) -> int:
    """Solve Part 1 for the given puzzle input."""
    return _reachable_sum(data, max_presses=3)


def solve_part2(data: str) -> int:
    """Solve Part 2 for the given puzzle input."""
    return _reachable_sum(data, max_value=9999)


def _run_tests() -> None:
    example_input = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve_part1(example_input) == 4268
    assert solve_part2(example_input) == 35332647


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
