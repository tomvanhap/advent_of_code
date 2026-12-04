from pathlib import Path


def _min_instructions(barcode: str) -> int:
    """Return the shortest repeating instruction length matching all known positions."""
    n = len(barcode)
    known = [(i, c) for i, c in enumerate(barcode) if c != "?"]
    for k in range(1, n + 1):
        seen: dict[int, str] = {}
        ok = True
        for i, c in known:
            r = i % k
            prev = seen.get(r)
            if prev is None:
                seen[r] = c
            elif prev != c:
                ok = False
                break
        if ok:
            return k
    return n


def solve_part1(data: str) -> int:
    """Solve Part 1 for the given puzzle input."""
    return sum(_min_instructions(line.strip()) for line in data.splitlines() if line.strip())


def solve_part2(data: str) -> int:
    """Solve Part 2 for the given puzzle input."""
    giant_barcode = "".join(line.strip() for line in data.splitlines() if line.strip())
    return _min_instructions(giant_barcode)


def _run_tests() -> None:
    part1_examples = [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ]
    for barcode, expected in part1_examples:
        assert _min_instructions(barcode) == expected
    assert solve_part1("\n".join(b for b, _ in part1_examples)) == 16

    part2_example = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""
    assert solve_part2(part2_example) == 16


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
