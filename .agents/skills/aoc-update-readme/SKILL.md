---
name: aoc-update-readme
description: >-
  Update the repository README.md with new or modified Advent of Code day entries.
  Use this skill whenever a new day is added, a puzzle title changes, or the user
  asks to update the Advent of Code README.
---

# Update Advent of Code README

Keep `README.md` at the repository root synchronized with the `day<N>/` solution directories.

## Steps

1. **Discover day folders**:
   List `day*` directories in the repository root and check which ones contain `solution.py` and `input.txt`.
2. **Read `README.md`**:
   Inspect the `## Days` section to see which days are already listed.
3. **Determine the puzzle title**:
   - Use the puzzle title provided by the user or found in the puzzle/solution comments.
   - If the title is unknown, ask the user for the Day `<N>` puzzle title before inventing one.
4. **Update `## Days` in `README.md`**:
   Keep entries sorted numerically by day (`Day 1`, `Day 2`, ..., `Day 10`, etc.) using this exact format:

   ```markdown
   - **Day <N>: <Puzzle Title>** — [`day<N>/solution.py`](day<N>/solution.py) | [`day<N>/input.txt`](day<N>/input.txt)
     - Run: `python day<N>/solution.py`
   ```

   - Omit the `input.txt` link only if `day<N>/input.txt` does not exist.
5. **Verify**:
   - Confirm every linked file path in `README.md` exists on disk.
   - Run `python day<N>/solution.py` for any newly added day to verify the documented command succeeds.
