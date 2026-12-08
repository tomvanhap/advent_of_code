import math
from pathlib import Path
import re

_SEED_RE = re.compile(r"^Seed:\s*(\S+)$")
_START_RE = re.compile(r"^Password start:\s*(\d+)$")
_LENGTH_RE = re.compile(r"^Password length:\s*(\d+)$")


def parse_input(data: str) -> tuple[str, int, int]:
    """Parse seed, 1-based password start, and password length from input."""
    seed: str | None = None
    start: int | None = None
    length: int | None = None

    for raw_line in data.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := _SEED_RE.match(line):
            seed = m.group(1)
        elif m := _START_RE.match(line):
            start = int(m.group(1))
        elif m := _LENGTH_RE.match(line):
            length = int(m.group(1))
        else:
            raise ValueError(f"Unrecognized line: {line!r}")

    if seed is None or start is None or length is None:
        raise ValueError("Missing required input fields (Seed, Password start, Password length)")

    return seed, start, length


def extend_seed(seed: str, target_length: int) -> str:
    """Extend the seed until its length is at least target_length."""
    s = seed
    step = 1
    while len(s) < target_length:
        # Step N (1-based) copies N letters starting at the Nth letter in reverse.
        chunk = s[step - 1 : 2 * step - 1]
        if len(chunk) < step:
            raise ValueError(f"String too short at step {step}: len={len(s)}")
        s += chunk[::-1]
        step += 1
    return s


def solve_part1(data: str) -> str:
    """Solve Part 1 for the given puzzle input."""
    seed, start, length = parse_input(data)
    end_idx = start - 1 + length
    extended = extend_seed(seed, end_idx)
    return extended[start - 1 : end_idx]


def char_at(seed: str, pos: int) -> str:
    """Return the 1-based character at pos in the infinitely extended seed."""
    n_seed = len(seed)
    while pos > n_seed:
        d = pos - n_seed
        step = math.isqrt(2 * d)
        while step * (step + 1) // 2 < d:
            step += 1
        while (step - 1) * step // 2 >= d:
            step -= 1
        offset = d - (step - 1) * step // 2
        pos = 2 * step - offset
    return seed[pos - 1]


def solve_part2(data: str) -> str:
    """Solve Part 2 for the given puzzle input."""
    seed, start, length = parse_input(data)
    actual_start = start + 100_000_000_000_000
    return "".join(char_at(seed, actual_start + i) for i in range(length))


def _run_tests() -> None:
    example = """
    Seed: abcde
    Password start: 60
    Password length: 8
    """
    assert extend_seed("abcde", 71) == (
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    )
    assert solve_part1(example) == "dceacbed"
    assert solve_part2(example) == "edebcaac"


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
