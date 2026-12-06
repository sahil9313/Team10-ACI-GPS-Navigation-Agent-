# PS10 — Part 1 ↔ Part 2 interface contract

Group 10, ZG557 Assignment 1 (GPS Navigation Agent). Part 2 owner: Aman.
This document is the binding contract between Part 1 (input parsing &
grid model) and Part 2 (A* search core). Part 2 is implemented in
`ps10_part2_astar.py`; it was verified against the sample in
`ps10_sample_input.txt` (see `ps10_part2_test_report.md`).

## 1. What Part 2 provides

```python
astar_search(grid, cost, start, goal, neighbours=None) -> dict
```

* `grid` — 2D list of ints, `1` = passable cell, `0` = blockade.
* `cost` — 2D list of ints, **same shape as `grid`**, points per cell
  (+5 near a safe place, −5 near a water body, −3 on a flooded road).
* `start`, `goal` — `(row, col)` tuples of ints.
* `neighbours` — optional callable `neighbours(cell) -> iterable of
  (row, col)`. If omitted, Part 2 uses its built-in
  `default_neighbours(grid, cell)`.

Return value — a dict (never an exception for a merely unreachable goal):

| Key | Meaning | Sample value |
|---|---|---|
| `found` | `True` if a path was found, `False` otherwise | `True` |
| `path` | list of `(row, col)` from start to goal, or `None` | 15 cells, see §4 |
| `path_cost` | converted-cost total = the "Path cost" printed in the sample output (§3), or `None` | `38` |
| `points` | raw points total along the path (sum of the cost-matrix values), or `None` | `42` |
| `nodes_expanded` | nodes popped from the open list and expanded = the PDF's "space complexity" | `33` |
| `open_size_at_goal` | nodes still in the open list when the goal was popped | `7` |
| `max_open_size` | largest size the open list reached | `10` |
| `elapsed_seconds` | wall time of the search loop only (the "time complexity") | ~`0.00014` |

Helper functions Part 3 may use:

```python
manhattan(a, b)                    # Manhattan distance between two cells
default_neighbours(grid, cell)     # 4-directional, passable neighbours
path_points(path, cost)            # raw points total along a path
path_cost(path, cost)              # converted-cost total of a path (== g(goal))
```

## 2. What Part 1 must provide

* `grid` and `cost` as 2D lists of ints, same number of rows and same
  row lengths. Part 2 raises `ValueError` (with a clear message) if the
  shapes differ, if either matrix is empty, if `start`/`goal` are not
  `(row, col)` integer pairs, if either is outside the grid, or if
  either lies on a blockade cell (`grid` value 0). Part 1 should catch
  these and report them as "invalid input" — Part 2 never prints them.
* If Part 1 supplies its own `neighbours` callable, it **must**:
  * take one cell `(row, col)` and return an iterable of `(row, col)`;
  * yield only cells that are inside the grid and passable
    (`grid` value 1);
  * generate **4-directional neighbours only** — up/down/left/right.
    No diagonal moves, ever (the PDF forbids them).
  * never yield a blockade cell.
  Part 2 still validates `start`/`goal` against `grid` itself, so the
  grid must be passed even when a custom neighbour function is given.
* If Part 1 does **not** supply `neighbours`, Part 2 uses
  `default_neighbours(grid, cell)`, which implements exactly the rules
  above (generation order: right, down, left, up — the sample result is
  invariant to this order; it is fixed only so runs are reproducible).

## 3. The cost convention (read this before touching the code)

The cost matrix holds **points**, not costs. The assignment wants the
route with the **maximum points** that also uses the **fewest squares**.
A* minimises a cost, so each cell's movement cost is the points "given
up" by stepping on it:

```
step_cost(cell) = MAX_POINTS - points[cell]
```

`MAX_POINTS` is the largest value in the cost matrix (5 in the sample);
it is read from the matrix at run time, never hard-coded. A 5-point cell
then costs 0 to enter, a 0-point cell costs 5, and a −3 (flooded) cell
costs 8 — the search prefers safe cells and avoids flooded ones.

The accumulated cost `g` is initialised to the **start cell's points
value** (`g[start] = points[start]`) and then adds `step_cost` for every
cell entered. The path cost is therefore:

```
path cost = points[start] + sum(MAX_POINTS - points[c])
                                  over the cells entered after the start
```

Sample arithmetic: `5 + 33 = 38`, which reproduces the PDF's sample
output exactly. **The raw points total along the sample path is 42, and
the sum excluding the start cell is 37 — neither is 38.** The 38 is the
converted-cost total above, not the raw points total. Part 3 must print
`path_cost` (the converted total) as "Path cost", not `points`.

Why this conversion and not a plain cost-minimising A*: if `g` simply
accumulated the raw points (minimising), the search routes *through*
the flooded −3 cells (they lower `g`) and returns a 15-cell path worth
only 20 points — the opposite of "maximum points". If `g` counted 1 per
step with naive tie-breaking, it returns a 33-point path. Only the
conversion above returns the sample path, which is the unique
maximum-points shortest path (verified by enumerating all 45 monotone
14-move paths and by an independent Dijkstra run — see the test report).

## 4. Sample reference values (from the PDF, verified by Part 2)

* Transition matrix / cost matrix: as in `ps10_sample_input.txt`
  (8×8, copied verbatim from the assignment PDF, pages 1–2).
* Start `(0, 0)`, goal `(7, 7)`.
* Expected path:
  `[(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 4), (2, 5),
  (3, 5), (4, 5), (5, 5), (5, 6), (6, 6), (6, 7), (7, 7)]`
* Expected path cost: `38`. Raw points total: `42`.
* Nodes expanded: `33`. Open list at goal: `7`. Max open list: `10`.
* Elapsed: ~`0.00014` s (same order as the sample's `0.000156…` s).

## 5. Input-file format (for Part 1's parser)

The PDF shows the sample input as the two matrices in Python-list
syntax, one row per line. The PDF does **not** show start/goal in the
file — they appear in the sample *output* text ("For a start position
of (0, 0) and goal position of (7, 7)"). The group's Part 1 spec reads
"transition matrix, cost matrix, start & goal" from `inputPS10.txt`, so
the agreed file format is:

```
# comments start with '#'
[1, 1, 1, 1, 0, 0, 1, 1]     <- transition matrix rows (1 = passable)
...                            (one row per line, Python-list syntax)
# Cost matrix: ...             <- marker line; everything after it is
[5, 2, 2, 0, 0, 0, 0, 2]     <- the cost matrix (points per cell)
...
start: (0, 0)                  <- optional; default (0, 0)
goal: (7, 7)                   <- optional; default (rows-1, cols-1)
```

Part 1's parser must tolerate the `start:`/`goal:` lines being absent
(defaults above) and must treat the `# Cost matrix:` marker line as the
boundary between the two matrices — a comment that merely *mentions*
"cost matrix" is not the marker. `ps10_sample_input.txt` is the
reference fixture in exactly this format (it is a test fixture, **not**
`inputPS10.txt` — that file is Part 4's deliverable).

## 6. Error handling

* **Invalid input** (wrong shapes, out-of-bounds or blockade
  start/goal, malformed values): Part 2 raises `ValueError` with a
  specific message. Part 1 catches it and reports "invalid input".
* **Disconnected / unreachable goal**: Part 2 returns
  `{"found": False, "path": None, "path_cost": None, ...}` with the
  counts filled in. This is an explicit no-path result, **not** a crash.
  Part 3 must print a "no path" message in that case.
* **Start == goal**: returns `path = [start]`, `path_cost =
  points[start]`, `nodes_expanded = 0`.
* Part 2 does no file I/O. The `_load_sample_input` function and the
  `__main__` harness in `ps10_part2_astar.py` are **test-only**; they
  must be removed (or replaced by Part 1's parser) when the parts are
  merged into the final single `.py` file.

## 7. Open question for the group (flag before submission)

The PDF defines space complexity as "the number of nodes expanded"
and its sample output prints **9**. Part 2 counts exactly that and gets
**33** on the sample grid — and 9 cannot be an expansion count for a
15-cell path (at least 14 nodes must be expanded to reach the goal).
What 9 *does* match: the **maximum frontier (open-list) size, 9**,
when nodes are marked closed on generation; and the open-list size at
the goal (9) under the (f, h) tie-break of the uniform-cost variant.
So the reference implementation most likely counted a frontier size,
not expansions, despite the PDF's wording. Part 3 currently prints
`nodes_expanded` as "Space complexity" (the PDF's definition) and the
result dict also carries `open_size_at_goal` and `max_open_size`, so the
group can switch the printed value with a one-line change. **Please
confirm in the PS10 query thread which measure the evaluator expects
before the final merge** (see the test report for the full evidence).
