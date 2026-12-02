---
name: aoc-new-day
description: >-
  Scaffold a new Advent of Code day directory with solution.py and input.txt
  matching this repository's conventions. Use this skill when the user asks to
  create, set up, or start a new Advent of Code day.
---

# Scaffold New Advent of Code Day

Create a new `day<N>/` folder matching the repository's structure and Python conventions.

## Steps

1. **Determine the day number `<N>`**:
   - Use the day number specified by the user, or inspect existing `day*` directories and pick the next integer.
2. **Create `day<N>/input.txt`**:
   - If the user provided puzzle input, write it to `day<N>/input.txt`.
   - Otherwise, create an empty `day<N>/input.txt` placeholder and note that input still needs to be pasted in.
3. **Create `day<N>/solution.py`**:
   - Use [solution_template.py](./resources/solution_template.py) as the starting structure (`solve_part1`, `solve_part2`, `_run_tests`, and `Path(__file__).with_name("input.txt")` in `__main__`).
   - Add example assertions from the puzzle description into `_run_tests()`.
4. **Verify the scaffold**:
   - Run `python day<N>/solution.py` to confirm there are no syntax or import errors (if `input.txt` is still empty or placeholders remain, note that clearly).
5. **Update `README.md`**:
   - Once the puzzle title is known and `day<N>/solution.py` is ready, follow the `aoc-update-readme` skill to add Day `<N>` to `README.md`.
