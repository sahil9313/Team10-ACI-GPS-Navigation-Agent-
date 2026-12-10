# PS10 - GPS Navigation Agent: design and verification

## 1. Scope and interpretation

Parts 1-4 are implemented in [single.ipynb](single.ipynb). The equivalent
[single.py](single.py) is the PDF's required single-file submission format.
Neither imports the old `Part2_AStar` implementation. Both contain all
implementation and tests; no project modules or third-party packages are
needed to run the Python file. Notebook execution additionally needs Jupyter.
Python 3.10+ syntax is used; execution was verified on Python 3.14.

The PDF requests maximum points and fewer squares without defining their
priority or explaining the sample's cost calculation. After reverifying the
original Part 2 implementation, the approved convention is to preserve its
**converted path cost**:

```text
M = maximum value in the entire cost matrix, including blocked cells
entry_cost(v) = M - points[v]
path_cost = points[start] + sum(entry_cost(v) for v in path[1:])
```

The solver minimises this converted cost, not the raw point sum or a
shortest-first lexicographic objective. Safer entered cells cost less, and
longer safe detours may beat shorter expensive routes. Entry costs are
nonnegative; zero-cost cycles do not improve the accumulated cost. The
start's points are a fixed initial offset, even when negative.

### PDF sample discrepancies: instructor clarification still needed

The PDF's exact 15-cell path and converted cost **38** are reproduced:
`5 + sum(5 - points[v] for v in path[1:]) = 5 + 33 = 38`.
Raw points are **42** including the start or **37** excluding it, but neither
is the chosen path-cost definition. The separate `points` result field retains
the raw total including the start. The conversion is the group's convention,
not a formula explicitly specified in the PDF.

A 15-cell path needs 14 moves and at least 14 node expansions. The PDF's
**9** cannot therefore mean nodes expanded for that route. This implementation
measures actual expansions, excluding the unexpanded goal, and obtains **36**
on the sample. The original Part 2 returns **33**, not 9, as its own test report
states. The count changed because the integrated solver uses an admissible
heuristic (see below), not because the counter's definition changed. It does
not substitute frontier size for expansion count.

The path and cost checks pass; the expansion-count discrepancy remains.
Do not claim exact compliance with every sample number. Obtain clarification
in the assignment discussion before submission. The sample runtime is also
not an expected constant: execution time depends on the machine and run.

## 2. Logical modules within one file

| Part | Functions | Responsibility |
|---|---|---|
| 1 | `read_problem`, `read_input`, `load_grid` | File parsing and endpoint resolution |
| 1 | `parse_position`, `validate_matrices`, `validate_endpoint` | Structural/type/value validation |
| 1 | `get_neighbors`, `is_reachable` | Four-directional model and optional connectivity query |
| 2 | `manhattan`, `astar_search`, `path_cost`, `path_points` | Optimal converted-cost search, reconstruction, separate raw points |
| 3 | `format_report`, `run_part3`, `run_part3_from_file`, `main` | Report, files, explicit errors, CLI |
| 4 | `NavigationTests`, `run_tests` | Isolated tests and persisted execution report |

Matrices are rectangular lists of integer lists. Transition `1` means passable;
`0` means blockade. Coordinates are zero-based `(row, column)` tuples.
The cost matrix contains signed points, not nonnegative edge distances.
Booleans, floats, malformed rows, ragged matrices, and invalid endpoints are
rejected. All integer scores are allowed: the PDF itself includes `-1`.
No diagonal movement or entry onto a blocked cell is possible.

The parser enforces the assignment's **8x8** file format. The search API also
accepts arbitrary rectangular grids, which is exercised by the tests.
`load_grid` returns `(grid, costs, start, goal)`; `read_input` preserves the
two-matrix interface. Explicit start/goal arguments override file coordinates;
missing coordinates are prompted, not silently set to sample positions.

Supported input is the PDF's `Transition matrix:` and `Cost matrix:` followed
by eight bracketed rows each. Optional `start:` / `goal:` lines follow the
matrices. Blank lines, UTF-8 BOM, comments and inline comments are accepted.
For compatibility with the earlier group fixture, transition rows may start
without a heading and `# Cost matrix: description` is also a separator.
Duplicate/misordered headings, extra/missing rows, malformed coordinates,
and data after endpoint declarations are rejected with explicit messages.

Disconnected valid endpoints are not malformed input. A* exhausts the reachable
component, returns `found=False`, and produces a no-path report with measured
complexities. A preliminary BFS is unnecessary duplicated work, so connectivity
is handled by A*; `is_reachable` is available for separate validation.
Invalid input does not overwrite an existing report. Read/write/encoding errors
are reported on stderr; CLI failures and unreachable routes return status 1.

## 3. A* objective, heuristic and correctness

The search uses the same scalar cost convention as the original Part 2:

```text
g(start) = points[start]
g(v) = g(parent) + M - points[v]
minimum_step = min(M - points[v] for every passable v)
h(node) = Manhattan(node, goal) * minimum_step
f = g + h
d = Manhattan(node, goal)
M = maximum points in the entire matrix
```

The priority queue orders by `(f, h, insertion_counter)`, preserving Part 2's
deterministic tie structure. `best` stores the best discovered `g` for each
cell; `parent` reconstructs the route. A closed set records expanded cells;
outdated heap entries are skipped. A custom neighbor callback must obey the
same movement rules and its yielded coordinates are validated.

**Why the heuristic differs from original Part 2:** its unscaled Manhattan
heuristic assumes entry costs of at least one, but the conversion permits
zero-cost moves. Reverification found a fully passable 4x4 counterexample:

```text
[0, 0, 5, 0]
[2, 0, 5, 0]
[2, 2, 0, 5]
[2, 5, 5, 0]
```

From `(0, 0)` to `(3, 3)`, original Part 2 returns 15 although the optimal
converted cost is 14. A regression test now covers this exact case.

Every move costs at least `minimum_step` and changes Manhattan distance by
at most one. Therefore the scaled heuristic is admissible and consistent:
`h(u) <= entry_cost(v) + h(v)` for neighboring cells. Closing on pop is safe,
and the first popped goal has minimum converted cost. When the best-point
cell is passable, `minimum_step` is zero: A* correctly degenerates to
uniform-cost/Dijkstra search. This occurs on the sample. If maximum points
occur only on blocked cells, a positive scale can be used.

Each expanded node has its neighbors enumerated once. The popped goal is not
expanded; start==goal therefore reports zero expansions. Signed points are
converted using the agreed formula and independently checked against the
returned path in tests; the raw total is checked separately.
Timing uses `perf_counter` from A* entry through result construction, including
input validation, frontier setup, search and path reconstruction, but not file
reading, user prompts or report writing. The recorded endpoint precedes the
final dictionary return overhead.

For `V` passable cells and at most `E <= 4V` directed edges, time is
`O((V+E) log V)` and working space is `O(V+E)` (effectively `O(V)` on this grid).
The assignment's printed "space complexity" is an **expansion count**, not
this asymptotic memory bound. Printed "time complexity" is elapsed seconds,
not an asymptotic operation count.

**Alternative model:** explicitly construct adjacency lists and run
Bellman-Ford relaxation on converted edge costs. This handles the same metric
without a heuristic, but costs `O(VE)` time and `O(V+E)` space, usually slower
than heap-based A*. The tests use independent Bellman-Ford relaxation as an
oracle; production code generates neighbors lazily instead of storing a graph.

## 4. Execution, verification, and submission

From this directory:

```powershell
python .\single.py
python .\single.py --input inputPS10.txt --output outputPS10.txt
python .\single.py --start "6,6" --goal "1,2"
python .\single.py --test
```

For the notebook, select a Python kernel, run from this directory and run all
cells. The test cell writes [test_report.md](test_report.md), then the final
cell produces [outputPS10.txt](outputPS10.txt). In Colab, upload
[inputPS10.txt](inputPS10.txt) through the Files panel first. No upload prompt,
Colab-only dependency, early A* invocation, duplicated runner, or diagnostic
print helper is part of the navigation output.

The test suite covers the official sample, parser errors, API errors,
unreachable endpoints, start==goal, 4-neighbor legality, negative/zero points,
converted-cost safe detours, zero-cost heuristic regression, rectangular/different inputs,
CLI/prompt overrides, output formatting, file/stdout equality, and I/O errors.
It independently checks expansions and compares **120 seeded random grids**
against a Bellman-Ford oracle. Tests use temporary directories and do
not overwrite submission input/output. Exact report formatting is checked with
a controlled clock; ordinary runs measure actual elapsed time.

[inputPS10.txt](inputPS10.txt) contains the PDF's matrices plus its start/goal.
The generated [outputPS10.txt](outputPS10.txt) contains only the required report
lines. [test_report.md](test_report.md) records real test execution separately.

The PDF also requires a handwritten/scanned design PDF of at most four pages,
a contribution spreadsheet with actual registration numbers and contributions,
and the final group ZIP. This explanation is a reference for that design, not
a replacement for a handwritten submission. Those personal/group deliverables
have not been fabricated or submitted. The older `Part2_AStar` reports describe
the original solver: its cost convention is preserved here, but its unscaled
heuristic is corrected. Those historical files have not been rewritten.
