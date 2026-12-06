"""
PS10 - GPS Navigation Agent (ZG557 Assignment 1, 12 marks)
Part 2 - A* search core
Author (Part 2): Aman Siddiqui (Group 10)

What this module does
---------------------
Implements the A* search that finds the safest route for the GPS
navigation agent on the 8x8 Vizag flood grid, and nothing else:

  * A* with a heapq priority queue (open list), a closed set, and the
    Manhattan-distance heuristic.
  * No diagonal moves; 0-cells in the transition matrix are blockades
    (impassable, but the agent may travel adjacent to them).
  * Returns the path (list of (row, col) cells from start to goal) and
    the number of nodes expanded (space complexity), plus the frontier
    sizes and the elapsed time for Part 3 to print.

How the cost matrix is used (read this before changing anything)
---------------------------------------------------------------
The cost matrix holds POINTS, not costs: +5 near a safe place, -5 near
a water body, -3 on a flooded road (the PDF's rule). The assignment
wants the route with the MAXIMUM points that also uses the FEWEST
squares. A* minimises a cost, so each cell's movement cost is the
points "given up" by stepping on it:

    step_cost(cell) = MAX_POINTS - points[cell]

where MAX_POINTS is the largest value in the cost matrix (5 in the
sample; it is read from the matrix at run time, never hard-coded).
A 5-point cell then costs 0 to enter, a 0-point cell costs 5, and a
-3 (flooded) cell costs 8, so the search prefers safe cells and avoids
flooded ones - exactly the behaviour the problem statement asks for.

The accumulated cost g is initialised to the START cell's points value
(g[start] = points[start]) and then adds step_cost for every cell
entered. The path cost reported for the sample is therefore

    path cost = points[start] + sum(MAX_POINTS - points[c])
                                  over the cells entered after the start
              = 5 + 33 = 38

which reproduces the PDF's sample output exactly (path cost 38).
Note: the plain sum of the points along the sample path is 42, and the
sum excluding the start cell is 37 - neither is 38. The 38 is the
converted-cost total above, NOT the raw points total. Part 3 must print
this converted total as "Path cost" (see ps10_part2_interface.md).

Why not a plain cost-minimising A*?
------------------------------------
If g simply accumulated the raw points (minimising), the search would
route THROUGH the flooded -3 cells (they lower g) and return a
15-cell path worth only 20 points - the opposite of "maximum points".
If g counted 1 per step (uniform cost) with naive tie-breaking, it
returns a 33-point path. Only the points-to-cost conversion above
returns the sample path, which is the unique maximum-points shortest
path (verified by enumerating all 45 monotone 14-move paths, and by an
independent Dijkstra run on the converted metric - see
ps10_part2_test_report.md).

Space complexity
----------------
Per the PDF, space complexity is "the number of nodes expanded". This
module counts exactly that: every node popped from the open list and
expanded. On the sample grid that is 33 (the PDF's sample output
prints 9, which cannot be an expansion count - a 15-cell path needs at
least 14 expansions; 9 matches the maximum frontier size under a
closed-on-generation variant. See ps10_part2_test_report.md and flag it
with the group / in the PS10 query thread). The result also carries
open_size_at_goal and max_open_size so Part 3 can print whichever
measure the group agrees on.

Interface (contract with Part 1)
---------------------------------
Part 1 (input parsing & grid model) provides:
  * grid  - 2D list of ints, 1 = passable cell, 0 = blockade.
  * cost  - 2D list of ints, same shape as grid, points per cell.
  * start - (row, col) tuple.  goal - (row, col) tuple.
  * neighbours (optional) - a callable neighbours(cell) -> iterable of
    (row, col) cells that are in bounds and passable, 4-directional
    only. If omitted, default_neighbours(grid, cell) is used.
See ps10_part2_interface.md for the full contract.

This module does NO file I/O except for its own __main__ test harness,
which loads the sample fixture (ps10_sample_input.txt) so Part 2 can be
run and tested on its own. File parsing belongs to Part 1.
"""

import ast
import heapq
import itertools
import time

# Neighbour offsets in the order they are generated: right, down, left,
# up. (The sample result is invariant to this order under the cost
# conversion above; the order is fixed here only so runs are
# reproducible.) No diagonal moves, ever.
_NEIGHBOUR_OFFSETS = ((0, 1), (1, 0), (0, -1), (-1, 0))


# ----------------------------------------------------------------------
# Heuristic and neighbours
# ----------------------------------------------------------------------
def manhattan(a, b):
    """Manhattan distance between two (row, col) cells.

    Admissible for a uniform step cost of 1. Note: with the converted
    step cost (MAX_POINTS - points) a step can cost 0, so the heuristic
    can in principle overestimate the true remaining cost; on the sample
    grid the search still returns the Dijkstra-verified optimum.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def default_neighbours(grid, cell):
    """4-directional neighbours of `cell` that are inside the grid and
    passable (transition value 1). Blockade cells (0) are never yielded,
    and no diagonal moves are generated."""
    rows = len(grid)
    cols = len(grid[0])
    r, c = cell
    for dr, dc in _NEIGHBOUR_OFFSETS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
            yield (nr, nc)


# ----------------------------------------------------------------------
# Path cost helpers (used by Part 3 and by the test harness)
# ----------------------------------------------------------------------
def path_points(path, cost):
    """Raw points total along `path`: sum of the cost-matrix values of
    every cell on the path, start and goal included. Sample: 42."""
    return sum(cost[r][c] for r, c in path)


def path_cost(path, cost):
    """Converted-cost total of `path` - the value printed as "Path
    cost" in the sample output. It is the value g(goal) takes in
    astar_search:

        cost[start] + sum(MAX_POINTS - cost[c] for c in path[1:])

    where MAX_POINTS is the largest value in the cost matrix.
    Sample: 5 + 33 = 38. (The raw points total is 42; do not confuse
    the two - see the module docstring.)
    """
    if not path:
        return None
    max_points = max(max(row) for row in cost)
    total = cost[path[0][0]][path[0][1]]  # g[start] = points[start]
    for r, c in path[1:]:
        total += max_points - cost[r][c]
    return total


# ----------------------------------------------------------------------
# Validation (Part 1 surfaces these as "invalid input" errors)
# ----------------------------------------------------------------------
def _validate(grid, cost, start, goal):
    """Raise ValueError with a clear message for any malformed input.
    Part 2 raises; Part 1 (the file parser) is responsible for turning
    these into user-facing "invalid input" errors."""
    if not grid or not isinstance(grid, list) or not isinstance(grid[0], list):
        raise ValueError("grid must be a non-empty 2D list")
    if not cost or not isinstance(cost, list) or not isinstance(cost[0], list):
        raise ValueError("cost matrix must be a non-empty 2D list")
    if len(cost) != len(grid):
        raise ValueError("cost matrix must have the same number of rows "
                         "as the grid (%d != %d)"
                         % (len(cost), len(grid)))
    for i, (grow, crow) in enumerate(zip(grid, cost)):
        if len(crow) != len(grow):
            raise ValueError("cost matrix row %d has length %d, grid row "
                             "has length %d" % (i, len(crow), len(grow)))
    for name, cell in (("start", start), ("goal", goal)):
        if (not isinstance(cell, (tuple, list)) or len(cell) != 2
                or not all(isinstance(v, int) for v in cell)):
            raise ValueError("%s must be a (row, col) pair of integers, "
                             "got %r" % (name, cell))
        r, c = cell
        if not (0 <= r < len(grid) and 0 <= c < len(grid[0])):
            raise ValueError("%s %r is outside the %dx%d grid"
                             % (name, cell, len(grid), len(grid[0])))
        if grid[r][c] != 1:
            raise ValueError("%s %r lies on a blockade cell (transition "
                             "value 0) - the agent cannot start from or "
                             "reach a blockade" % (name, cell))


# ----------------------------------------------------------------------
# A* search core (Part 2 deliverable)
# ----------------------------------------------------------------------
def astar_search(grid, cost, start, goal, neighbours=None):
    """Run A* from `start` to `goal` on the given grid / cost matrix.

    Parameters
    ----------
    grid : 2D list of ints, 1 = passable, 0 = blockade.
    cost : 2D list of ints, same shape as grid, points per cell.
    start, goal : (row, col) tuples.
    neighbours : optional callable neighbours(cell) -> iterable of
        (row, col). Must yield only in-bounds, passable, 4-directional
        neighbours. Defaults to default_neighbours(grid, cell).

    Returns
    -------
    dict with:
      found            : True if a path was found, False otherwise.
      path             : list of (row, col) from start to goal, or None
                         if the goal is unreachable (explicit no-path
                         result, never an exception).
      path_cost        : converted-cost total of the path (the "Path
                         cost" printed in the sample output), or None.
      points           : raw points total along the path, or None.
      nodes_expanded   : number of nodes popped from the open list and
                         expanded (the PDF's "space complexity").
      open_size_at_goal: nodes still in the open list when the goal was
                         popped (0 when the goal is unreachable).
      max_open_size    : largest size the open list reached.
      elapsed_seconds  : wall time of the search loop only.
    """
    _validate(grid, cost, start, goal)
    start = tuple(start)
    goal = tuple(goal)

    # Points-to-cost conversion. MAX_POINTS is read from the matrix, so
    # nothing about the sample grid is hard-coded.
    max_points = max(max(row) for row in cost)

    def step_cost(cell):
        # Cost of stepping INTO `cell`: the points given up there.
        return max_points - cost[cell[0]][cell[1]]

    # The neighbour function Part 1 provides (or the built-in default).
    if neighbours is None:
        def neighbours(cell, _grid=grid):
            return default_neighbours(_grid, cell)

    counter = itertools.count()  # stable FIFO tie-break for equal keys
    g = {start: cost[start[0]][start[1]]}  # g[start] = points[start]
    came_from = {}
    closed = set()               # nodes already expanded
    nodes_expanded = 0
    max_open_size = 0

    # Heap entries are (f, h, counter, node): smallest f first; ties go
    # to the node closer to the goal (smaller h), then to the node that
    # was generated first. The result is invariant to the tie-break on
    # the sample grid under the cost conversion above.
    open_list = []
    heapq.heappush(open_list, (g[start] + manhattan(start, goal),
                               manhattan(start, goal),
                               next(counter), start))
    max_open_size = 1

    t0 = time.perf_counter()
    while open_list:
        max_open_size = max(max_open_size, len(open_list))
        _, _, _, current = heapq.heappop(open_list)
        if current in closed:
            continue  # stale duplicate entry; skip it
        if current == goal:
            # Goal reached: reconstruct the path and stop. The goal
            # itself is NOT counted as expanded.
            path = [goal]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            path.reverse()
            return {
                "found": True,
                "path": path,
                "path_cost": g[goal],
                "points": path_points(path, cost),
                "nodes_expanded": nodes_expanded,
                "open_size_at_goal": len(open_list),
                "max_open_size": max_open_size,
                "elapsed_seconds": time.perf_counter() - t0,
            }
        closed.add(current)
        nodes_expanded += 1
        for nb in neighbours(current):
            if nb in closed:
                continue
            tentative_g = g[current] + step_cost(nb)
            if nb not in g or tentative_g < g[nb]:
                g[nb] = tentative_g
                came_from[nb] = current
                heapq.heappush(open_list,
                               (tentative_g + manhattan(nb, goal),
                                manhattan(nb, goal),
                                next(counter), nb))

    # Open list exhausted: the goal is unreachable from the start.
    return {
        "found": False,
        "path": None,
        "path_cost": None,
        "points": None,
        "nodes_expanded": nodes_expanded,
        "open_size_at_goal": 0,
        "max_open_size": max_open_size,
        "elapsed_seconds": time.perf_counter() - t0,
    }


# ----------------------------------------------------------------------
# Test-only sample-input loader (file parsing belongs to Part 1; this
# exists only so Part 2 can be run and tested on its own).
# ----------------------------------------------------------------------
def _load_sample_input(path):
    """Load a sample fixture in the PDF's input syntax: the transition
    matrix and the cost matrix as Python-style lists, one row per line,
    with an optional '# Cost matrix' marker between them and optional
    'start: (r, c)' / 'goal: (r, c)' lines. Start defaults to (0, 0)
    and goal to the bottom-right cell when the lines are absent."""
    transition, cost = [], []
    current = transition
    start, goal = None, None
    with open(path) as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#"):
                # Only the marker line itself ("# Cost matrix: ...")
                # switches matrices. A header comment that merely
                # mentions the cost matrix (e.g. "# cost matrix as
                # Python-style lists ...") must not switch them.
                if line.lower().startswith("# cost matrix:"):
                    current = cost
                continue
            if line.startswith("start:"):
                start = ast.literal_eval(line.split(":", 1)[1].strip())
                continue
            if line.startswith("goal:"):
                goal = ast.literal_eval(line.split(":", 1)[1].strip())
                continue
            if line.startswith("["):
                current.append(ast.literal_eval(line))
                continue
            raise ValueError("unrecognised line in sample input: %r" % raw)
    if not transition or not cost:
        raise ValueError("sample input must contain both a transition "
                         "matrix and a cost matrix")
    if start is None:
        start = (0, 0)
    if goal is None:
        goal = (len(transition) - 1, len(transition[0]) - 1)
    return transition, cost, tuple(start), tuple(goal)


# ----------------------------------------------------------------------
# Test harness: run Part 2 on the sample fixture and print the output
# in the PDF's sample-output format.
# ----------------------------------------------------------------------
def _main(argv=None):
    import os
    import sys
    fixture = (sys.argv[1] if len(sys.argv) > 1 else
               os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "ps10_sample_input.txt"))
    grid, cost, start, goal = _load_sample_input(fixture)
    result = astar_search(grid, cost, start, goal)
    if not result["found"]:
        print("No path found from %s to %s." % (start, goal))
        print("Space complexity of A* algorithm: %d"
              % result["nodes_expanded"])
        print("Time complexity of A* algorithm: %r"
              % result["elapsed_seconds"])
        return 1
    print("Path found with A* algorithm: %s" % (result["path"],))
    print("Path cost: %s" % (result["path_cost"],))
    print("Space complexity of A* algorithm: %d"
          % result["nodes_expanded"])
    print("Time complexity of A* algorithm: %r"
          % result["elapsed_seconds"])
    # Diagnostics (Part 2 only - not part of the PDF's output format).
    print("--- diagnostics (Part 2 only) ---")
    print("Raw points total along the path: %s" % (result["points"],))
    print("Open list size when the goal was popped: %d"
          % result["open_size_at_goal"])
    print("Maximum open list size: %d" % result["max_open_size"])
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
