# PS10 — Part 2 test report (A* search core)

Group 10, ZG557 Assignment 1. Part 2 owner: Aman.
Module: `ps10_part2_astar.py`. Fixture: `ps10_sample_input.txt`
(8×8 transition + cost matrices copied verbatim from the assignment
PDF, pages 1–2; start `(0, 0)`, goal `(7, 7)`).
Run with: `python3 ps10_part2_astar.py ps10_sample_input.txt`
(also exercised through the API in the edge-case tests below).

## 1. Sample verification (PDF sample output vs Part 2)

| Item | PDF sample output | Part 2 output | Verdict |
|---|---|---|---|
| Path | `[(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 4), (2, 5), (3, 5), (4, 5), (5, 5), (5, 6), (6, 6), (6, 7), (7, 7)]` | identical, cell for cell | ✅ exact |
| Path cost | `38` | `38` | ✅ exact |
| Space complexity | `9` | `33` nodes expanded | ⚠️ see §3 |
| Time complexity | `0.0001565830025356263` s | ~`0.00014` s (stable over 3 runs: 0.000141, 0.000141, 0.000139) | ✅ same order |

Actual program output:

```
Path found with A* algorithm: [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 4), (2, 5), (3, 5), (4, 5), (5, 5), (5, 6), (6, 6), (6, 7), (7, 7)]
Path cost: 38
Space complexity of A* algorithm: 33
Time complexity of A* algorithm: 0.0001414219996149768
--- diagnostics (Part 2 only) ---
Raw points total along the path: 42
Open list size when the goal was popped: 7
Maximum open list size: 10
```

## 2. How the sample numbers were reproduced (the diagnosis)

The PDF's numbers are **not** reproduced by a naive reading, and the
convention that does reproduce them was found by testing A* variants
systematically (g-mode × tie-break × neighbour order × goal test), not
by fitting constants. Key facts:

* The plain sum of the cost-matrix values along the sample path is
  **42**, and the sum excluding the start cell is **37**. Neither is
  the printed **38**.
* The sample path is the **unique maximum-points shortest path**: of
  the 45 monotone 14-move paths from `(0, 0)` to `(7, 7)`, it is the
  only one worth 42 points (the worst is worth 20). It is also the
  optimum under the converted metric below (independent Dijkstra run:
  minimum converted cost 38, attained by exactly this path).
* A plain cost-minimising A* (`g` = accumulated raw points) does **not**
  return the sample path: it routes through the flooded −3 cells and
  returns a 15-cell path worth only 20 points (g = 15) — the opposite
  of the assignment's "maximum points" goal.
* A uniform-cost A* (`g` = 1 per step) with naive tie-breaking returns
  a 33-point (or 22-point) path, not the sample path.
* The convention that reproduces the sample path **and** the cost 38,
  robustly across every tie-break, neighbour order, goal test
  (on-pop / on-generate) and closed-set variant tried, is the
  **points-to-cost conversion**:

  ```
  step_cost(cell) = MAX_POINTS - points[cell]     (MAX_POINTS = 5, read
                                                    from the matrix)
  g[start]       = points[start]                  (= 5)
  h              = Manhattan distance to the goal
  f              = g + h
  ```

  Path cost = `points[start] + Σ (MAX_POINTS − points[c])` over the
  entered cells = `5 + 33 = 38`. A 5-point cell costs 0 to enter, a
  0-point cell costs 5, a −3 (flooded) cell costs 8, so the search
  prefers safe cells and avoids flooded ones — exactly the behaviour
  the problem statement asks for. Part 2 implements exactly this
  (see `ps10_part2_interface.md` §3).

* Caveat, stated honestly: with this conversion a step can cost 0, so
  the Manhattan heuristic can in principle overestimate the remaining
  cost (it assumes every step costs ≥ 1) and A* is not *guaranteed*
  optimal in general. On the sample grid it returns the
  Dijkstra-verified optimum, and the result is invariant across the
  implementation variants above, so this is the reference's convention
  as far as the sample can show it.

## 3. The space-complexity 9 discrepancy (open question)

Part 2 counts "nodes expanded" exactly as the PDF defines it (every
node popped from the open list and expanded) and gets **33** on the
sample grid. The PDF prints **9**. This is **not** a bug in Part 2:

* A 15-cell path needs at least 14 expansions to be found (every
  non-goal path node must be expanded to generate the next one), so 9
  **cannot** be an expansion count for this path under any A*.
* What 9 *does* match, measured on the same run:
  * maximum open-list (frontier) size **9**, when nodes are marked
    closed on generation (closed-on-pop gives 10);
  * open-list size at the goal **9**, under the (f, h) tie-break of
    the uniform-cost variant.
* So the reference implementation most likely counted a **frontier
  size**, not expansions, despite the PDF's wording. Part 2 returns all
  three numbers (`nodes_expanded` = 33, `open_size_at_goal` = 7,
  `max_open_size` = 10) so Part 3 can print whichever the group
  agrees on. **Action for the group: confirm in the PS10 query thread
  which measure the evaluator expects before the final merge.**
  Part 2 does not fudge its count to print 9.

## 4. Edge-case results (all run, all as specified)

| # | Case | Result |
|---|---|---|
| 1 | Unreachable goal (middle column all blockades, goal cut off) | `found: False`, `path: None`, `path_cost: None`, 3 nodes expanded — explicit no-path result, no crash ✅ |
| 2 | Start == goal `(0, 0)` | `path: [(0, 0)]`, `path_cost: 5`, `points: 5`, 0 expanded ✅ |
| 3 | Start on a blockade cell | `ValueError: start (1, 1) lies on a blockade cell ...` ✅ |
| 4 | Goal on a blockade cell | `ValueError: goal (1, 1) lies on a blockade cell ...` ✅ |
| 5 | Start outside the grid | `ValueError: start (0, 3) is outside the 3x3 grid` ✅ |
| 6 | Grid/cost shape mismatch | `ValueError: cost matrix must have the same number of rows as the grid (2 != 3)` ✅ |
| 7 | Different 4×4 grid (no hard-coding check) | Path `[(0,0),(0,1),(0,2),(0,3),(1,3),(2,3),(3,3)]`, cost `15`, points `25` — hand-verified ✅ |
| 8 | Custom `neighbours` callable (the Part 1 contract) | Same path and cost as the built-in neighbour function ✅ |
| 9 | Sample via the API (not the harness) | Path exact, cost `38`, points `42`, expanded `33`, open@goal `7`, max open `10`; standalone `path_cost()` agrees with the search's `g(goal)` ✅ |

## 5. No-hard-coding check

* The module contains **no** sample grid, cost matrix, start or goal
  values. `MAX_POINTS` is read from the cost matrix at run time; the
  only `(0, 0)` in the file is the documented default start in the
  test-only sample loader.
* Test 7 above runs the same code on a different 4×4 grid with a
  different cost matrix and start/goal, and returns the hand-verified
  correct answer — the code generalises to the evaluation input file.

## 6. What is still open (not Part 2's job)

* Parts 1, 3, 4, 5 are not written here. Part 3 must print
  `path_cost` (38), **not** the raw points total (42), as "Path cost".
* The space-complexity measure (33 vs the sample's 9) needs the
  group's decision — see §3 and `ps10_part2_interface.md` §7.
* Final merge into a single `.py` file (Part 5 / integration): Part 2's
  `_load_sample_input` and `__main__` harness are test-only and must be
  replaced by Part 1's parser in the merged file.
