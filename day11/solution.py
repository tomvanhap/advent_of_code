from pathlib import Path
from typing import NamedTuple


class Instruction(NamedTuple):
    """Parsed warehouse logistics instruction."""

    is_add: bool
    operand: int
    cond_op: str | None
    cond_val: int | None


def _parse_instructions(data: str) -> list[Instruction]:
    """Parse logistics software lines into structured instructions."""
    instructions: list[Instruction] = []
    for raw_line in data.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if " if " in line:
            stmt, cond = line.split(" if ")
            _, cond_op, cond_val_str = cond.split()
            cond_val: int | None = int(cond_val_str)
        else:
            stmt = line
            cond_op = None
            cond_val = None

        _, rhs = stmt.split(" = ")
        lhs_term, _, rhs_term = rhs.split()
        if lhs_term == "acc":
            instructions.append(Instruction(True, int(rhs_term), cond_op, cond_val))
        else:
            instructions.append(Instruction(False, int(lhs_term), cond_op, cond_val))
    return instructions


def _merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent closed integer intervals."""
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            if hi > prev_hi:
                merged[-1] = (prev_lo, hi)
        else:
            merged.append((lo, hi))
    return merged


def solve_part1(data: str, initial_acc: int = 2026) -> int:
    """Solve Part 1 for the given puzzle input."""
    acc = initial_acc
    for inst in _parse_instructions(data):
        if inst.cond_op == "<" and not (acc < inst.cond_val):
            continue
        if inst.cond_op == ">" and not (acc > inst.cond_val):
            continue
        acc = acc + inst.operand if inst.is_add else inst.operand - acc
    return acc


def solve_part2(data: str, target_acc: int = 2026) -> int:
    """Solve Part 2 for the given puzzle input."""
    intervals: list[tuple[int, int]] = [(target_acc, target_acc)]
    for inst in reversed(_parse_instructions(data)):
        next_intervals: list[tuple[int, int]] = []
        for lo, hi in intervals:
            if inst.is_add:
                ran_lo, ran_hi = lo - inst.operand, hi - inst.operand
            else:
                ran_lo, ran_hi = inst.operand - hi, inst.operand - lo

            if inst.cond_op is None:
                next_intervals.append((ran_lo, ran_hi))
            elif inst.cond_op == "<":
                assert inst.cond_val is not None
                ran_hi = min(ran_hi, inst.cond_val - 1)
                skip_lo, skip_hi = max(lo, inst.cond_val), hi
                if ran_lo <= ran_hi:
                    next_intervals.append((ran_lo, ran_hi))
                if skip_lo <= skip_hi:
                    next_intervals.append((skip_lo, skip_hi))
            else:
                assert inst.cond_val is not None
                ran_lo = max(ran_lo, inst.cond_val + 1)
                skip_lo, skip_hi = lo, min(hi, inst.cond_val)
                if ran_lo <= ran_hi:
                    next_intervals.append((ran_lo, ran_hi))
                if skip_lo <= skip_hi:
                    next_intervals.append((skip_lo, skip_hi))

        intervals = _merge_intervals(next_intervals)

    return sum(hi - lo + 1 for lo, hi in intervals)


def _run_tests() -> None:
    example = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""
    assert solve_part1(example) == 3545
    assert solve_part2(example) == 40


if __name__ == "__main__":
    _run_tests()
    puzzle_input = Path(__file__).with_name("input.txt").read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
