---
name: aoc-verify-solutions
description: >-
  Run and verify Advent of Code Python solutions and their built-in example tests.
  Use this skill when the user asks to test, run, or verify one or all days' solutions.
---

# Verify Advent of Code Solutions

Run solution scripts and confirm their built-in `_run_tests()` assertions and puzzle outputs succeed.

## Steps

1. **Select target days**:
   - If the user named specific day(s), run only those `day<N>/solution.py` files.
   - Otherwise, find all `day*/solution.py` files and sort them numerically by day number (not lexicographically).
2. **Run each solution**:
   - Execute `python day<N>/solution.py` from the repository root.
   - A non-zero exit code indicates a failed assertion in `_run_tests()` or a runtime error.
3. **Report results**:
   - Summarize pass/fail status per day along with the printed `Part 1` and `Part 2` answers.
   - If any day fails, show the traceback or failing assertion and identify the affected file.
