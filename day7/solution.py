from fractions import Fraction
from pathlib import Path
import re

_AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
_FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
_BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(
    data: str,
) -> list[tuple[str, ...]]:
    """Parse location instructions into structured rules."""
    rules: list[tuple[str, ...]] = []
    for raw_line in data.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := _AT_RE.match(line):
            rules.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := _FROM_RE.match(line):
            rules.append(
                ("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4))
            )
        elif m := _BETWEEN_RE.match(line):
            rules.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line!r}")
    return rules


def solve_coordinates(data: str) -> dict[str, tuple[int, int]]:
    """Solve uniquely determined 2D coordinates via sparse Gaussian elimination."""
    rules = parse_instructions(data)
    names = sorted({v for r in rules for v in r[1:] if isinstance(v, str)})
    idx = {name: i for i, name in enumerate(names)}

    rows: list[tuple[dict[int, Fraction], Fraction, Fraction]] = []
    for rule in rules:
        kind = rule[0]
        if kind == "at":
            _, name, x, y = rule
            rows.append(({idx[name]: Fraction(1)}, Fraction(x), Fraction(y)))
        elif kind == "from":
            _, name, dx, dy, ref = rule
            if name != ref:
                rows.append(
                    (
                        {idx[name]: Fraction(1), idx[ref]: Fraction(-1)},
                        Fraction(dx),
                        Fraction(dy),
                    )
                )
        elif kind == "between":
            _, name, a, b = rule
            coeffs: dict[int, Fraction] = {}
            coeffs[idx[name]] = coeffs.get(idx[name], Fraction(0)) + 2
            coeffs[idx[a]] = coeffs.get(idx[a], Fraction(0)) - 1
            coeffs[idx[b]] = coeffs.get(idx[b], Fraction(0)) - 1
            coeffs = {k: v for k, v in coeffs.items() if v != 0}
            if coeffs:
                rows.append((coeffs, Fraction(0), Fraction(0)))

    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}
    for row_coeffs, rx, ry in rows:
        d = dict(row_coeffs)
        while d:
            col = min(d)
            if col not in pivots:
                factor = d[col]
                pivots[col] = ({k: v / factor for k, v in d.items()}, rx / factor, ry / factor)
                break
            p_coeffs, prx, pry = pivots[col]
            factor = d[col]
            for k, v in p_coeffs.items():
                nv = d.get(k, Fraction(0)) - factor * v
                if nv == 0:
                    d.pop(k, None)
                else:
                    d[k] = nv
            rx -= factor * prx
            ry -= factor * pry

    for col in sorted(pivots, reverse=True):
        d, rx, ry = pivots[col]
        while True:
            sub_col = next((k for k in d if k != col and k in pivots), None)
            if sub_col is None:
                break
            p_coeffs, prx, pry = pivots[sub_col]
            factor = d.pop(sub_col)
            for k, v in p_coeffs.items():
                if k == sub_col:
                    continue
                nv = d.get(k, Fraction(0)) - factor * v
                if nv == 0:
                    d.pop(k, None)
                else:
                    d[k] = nv
            rx -= factor * prx
            ry -= factor * pry
        pivots[col] = (d, rx, ry)

    solved: dict[str, tuple[int, int]] = {}
    for col, (d, rx, ry) in pivots.items():
        if len(d) == 1 and rx.denominator == 1 and ry.denominator == 1:
            solved[names[col]] = (int(rx), int(ry))
    return solved


def _format_coord(coord: tuple[int, int]) -> str:
    return f"{coord[0]},{coord[1]}"


def solve_part1(data: str) -> str:
    """Solve Part 1: return the 'x,y' coordinates of SHOVEL."""
    coords = solve_coordinates(data)
    return _format_coord(coords["SHOVEL"])


def solve_part2(data: str) -> str:
    """Solve Part 2: return the 'x,y' coordinates of X."""
    coords = solve_coordinates(data)
    return _format_coord(coords["X"])


def _run_tests() -> None:
    example = """
    A is at 10606,13707
    B is +17,-161 from A
    C is -91,+60 from D
    E is at 10379,13888
    G is +0,-0 from H
    SHOVEL is between F and C
    F is at 9960,13817
    D is between E and B
    """
    assert solve_part1(example) == "10185,13797"


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
