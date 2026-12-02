from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_INDEX = {color: idx for idx, color in enumerate(COLORS)}


def _step_distance(curr: int, target: int) -> int:
    return (target - curr - 1) % len(COLORS) + 1


def solve_part1(program: str) -> int:
    """Return total distance traveled following the waypoint program starting at 'r'."""
    curr = COLOR_INDEX["r"]
    total = 0
    for ch in program.strip():
        target = COLOR_INDEX[ch]
        total += _step_distance(curr, target)
        curr = target
    return total


def solve_part2(program: str) -> int:
    """Return total distance after greedily picking the furthest available color each step."""
    cleaned = program.strip()
    counts = Counter(COLOR_INDEX[ch] for ch in cleaned)
    curr = COLOR_INDEX["r"]
    total = 0
    n = len(COLORS)
    for _ in range(len(cleaned)):
        for step in range(n, 0, -1):
            target = (curr + step) % n
            if counts[target] > 0:
                total += step
                counts[target] -= 1
                curr = target
                break
    return total


def _run_tests() -> None:
    assert solve_part1("obbvb") == 16
    assert solve_part1("roygbv") == 11
    assert solve_part1("vbgyor") == 30
    assert solve_part1("vvvvvv") == 35

    assert solve_part2("rybryb") == 32
    assert solve_part2("vrvbvg") == 33
    assert solve_part2("groovyyoyo") == 55
    assert solve_part2("roygbvroygbvroygbv") == 103


if __name__ == "__main__":
    _run_tests()
    program = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(program)}")
    print(f"Part 2: {solve_part2(program)}")
