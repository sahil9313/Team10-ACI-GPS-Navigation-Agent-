# %% [markdown]
# # PS10 - GPS Navigation Agent, Group 10
#
# Objective: minimise Part 2's converted cost, preserving its sample cost of 38.
# All implementation and tests are kept in this one file for submission.
# The notebook contains these same sections. See EXPLANATION.md for the
# design, usage, proof, and discrepancies in the PDF's sample.

# %%
"""Part 1: input parsing, validation, and four-directional grid model."""

import argparse
import ast
from collections import deque
from contextlib import redirect_stdout
import copy
import heapq
import io
import itertools
from pathlib import Path
import random
import re
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

Position = tuple[int, int]
Matrix = list[list[int]]
GRID_SIZE = 8
INPUT_FILE = "inputPS10.txt"
OUTPUT_FILE = "outputPS10.txt"
OFFSETS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def parse_position(text: str, label: str) -> Position:
    """Accept zero-based 'row, col' or '(row, col)', not bools or floats."""
    try:
        value = ast.literal_eval(text.strip())
    except (SyntaxError, ValueError) as error:
        raise ValueError(f"{label} must be entered as row, col.") from error
    if (type(value) is not tuple or len(value) != 2
            or any(type(index) is not int for index in value)):
        raise ValueError(f"{label} must contain two integer coordinates.")
    return value


def validate_matrices(grid: Matrix, costs: Matrix) -> None:
    """Validate rectangular matrices; the search API supports any grid size."""
    for label, matrix in (("Transition", grid), ("Cost", costs)):
        if (type(matrix) is not list or not matrix
                or any(type(row) is not list or not row for row in matrix)):
            raise ValueError(f"{label} matrix must be a non-empty 2D list.")
        if any(len(row) != len(matrix[0]) for row in matrix):
            raise ValueError(f"{label} matrix must be rectangular.")
        if any(type(value) is not int for row in matrix for value in row):
            raise ValueError(f"{label} matrix values must be integers.")
    if len(grid) != len(costs) or len(grid[0]) != len(costs[0]):
        raise ValueError("Transition and cost matrices must have the same shape.")
    if any(value not in (0, 1) for row in grid for value in row):
        raise ValueError("Transition values must be 0 or 1.")


def validate_endpoint(grid: Matrix, position: Position, label: str) -> None:
    if (type(position) is not tuple or len(position) != 2
            or any(type(index) is not int for index in position)):
        raise ValueError(f"{label} must contain two integer coordinates.")
    row, col = position
    if not (0 <= row < len(grid) and 0 <= col < len(grid[0])):
        raise ValueError(f"{label} {position} is outside the grid.")
    if grid[row][col] != 1:
        raise ValueError(f"{label} {position} is on a blocked cell.")


def get_neighbors(grid: Matrix, position: Position) -> list[Position]:
    row, col = position
    return [
        (row + dr, col + dc)
        for dr, dc in OFFSETS
        if (0 <= row + dr < len(grid) and 0 <= col + dc < len(grid[0])
            and grid[row + dr][col + dc] == 1)
    ]


def is_reachable(grid: Matrix, start: Position, goal: Position) -> bool:
    validate_endpoint(grid, start, "Start")
    validate_endpoint(grid, goal, "Goal")
    queue = deque([start])
    visited = {start}
    while queue:
        current = queue.popleft()
        if current == goal:
            return True
        for neighbor in get_neighbors(grid, current):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return False


def read_problem(filename: str | Path) -> tuple[Matrix, Matrix, Position | None, Position | None]:
    """Read PDF headings/list rows, or the group's commented-heading fixture."""
    grid: Matrix = []
    costs: Matrix = []
    matrices = {"transition": grid, "cost": costs}
    current = "transition"
    headings: set[str] = set()
    endpoints: dict[str, Position] = {}
    with open(filename, encoding="utf-8-sig") as source:
        for number, raw in enumerate(source, 1):
            line = raw.strip()
            if not line:
                continue
            marker = re.match(r"^#\s*(transition|cost) matrix:", line, re.I)
            heading = marker.group(1).lower() if marker else None
            if line.startswith("#") and heading is None:
                continue
            if heading is None:
                line = line.split("#", 1)[0].strip()
                if line.lower() in ("transition matrix:", "cost matrix:"):
                    heading = line.split()[0].lower()
            if heading is not None:
                if (heading in headings or endpoints
                        or (heading == "transition" and (grid or costs))
                        or (heading == "cost" and len(grid) != GRID_SIZE)):
                    raise ValueError(f"Line {number}: repeated or misplaced matrix heading.")
                headings.add(heading)
                current = heading
                continue
            coordinate = re.match(r"^(start|goal)\s*:\s*(.*)$", line, re.I)
            if coordinate:
                label, text = coordinate.groups()
                label = label.lower()
                if len(grid) != GRID_SIZE or len(costs) != GRID_SIZE:
                    raise ValueError(f"Line {number}: endpoints must follow both matrices.")
                if label in endpoints:
                    raise ValueError(f"Line {number}: repeated {label}.")
                endpoints[label] = parse_position(text, label.title())
                continue
            if endpoints:
                raise ValueError(f"Line {number}: matrix rows must precede endpoints.")
            try:
                row = ast.literal_eval(line)
            except (SyntaxError, ValueError) as error:
                raise ValueError(f"Line {number}: invalid matrix row.") from error
            if type(row) is not list or len(row) != GRID_SIZE:
                raise ValueError(f"Line {number}: expected a list of 8 values.")
            if any(type(value) is not int for value in row):
                raise ValueError(f"Line {number}: all values must be integers.")
            matrices[current].append(row)
            if len(matrices[current]) > GRID_SIZE:
                raise ValueError(f"Line {number}: too many {current} rows.")
    if "cost" not in headings or len(grid) != GRID_SIZE or len(costs) != GRID_SIZE:
        raise ValueError("Expected 8 transition rows followed by 8 cost rows.")
    validate_matrices(grid, costs)
    for label, endpoint in endpoints.items():
        validate_endpoint(grid, endpoint, label.title())
    return grid, costs, endpoints.get("start"), endpoints.get("goal")


def read_input(filename: str | Path) -> tuple[Matrix, Matrix]:
    grid, costs, _, _ = read_problem(filename)
    return grid, costs


def load_grid(filename: str | Path, start: Position | None = None,
              goal: Position | None = None) -> tuple[Matrix, Matrix, Position, Position]:
    """Explicit arguments override file endpoints; prompt only for missing ones."""
    grid, costs, file_start, file_goal = read_problem(filename)
    start = start if start is not None else file_start
    goal = goal if goal is not None else file_goal
    if start is None:
        start = parse_position(input("Enter start (row, col): "), "Start")
    if goal is None:
        goal = parse_position(input("Enter goal (row, col): "), "Goal")
    validate_endpoint(grid, start, "Start")
    validate_endpoint(grid, goal, "Goal")
    return grid, costs, start, goal


# %%
"""Part 2: A* with the group's points-to-cost convention."""


def manhattan(a: Position, b: Position) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def path_cost(path: list[Position], costs: Matrix) -> int:
    """Start points plus MAX_POINTS minus points for each entered cell."""
    maximum = max(map(max, costs))
    return costs[path[0][0]][path[0][1]] + sum(
        maximum - costs[row][col] for row, col in path[1:]
    )


def path_points(path: list[Position], costs: Matrix) -> int:
    """Raw points, distinct from the converted path cost."""
    return sum(costs[row][col] for row, col in path)


def astar_search(grid: Matrix, cost: Matrix, start: Position, goal: Position,
                 neighbours=None) -> dict:
    """Minimise start points plus the converted costs of entered cells.

    h = Manhattan distance * minimum possible entry cost.
    Zero-cost moves require h=0, reducing A* to uniform-cost search.
    Nodes expanded counts actual neighbour enumerations, excluding the goal.
    No input matrices are mutated. Unreachable goals return an explicit result.
    """
    started = time.perf_counter()
    validate_matrices(grid, cost)
    validate_endpoint(grid, start, "Start")
    validate_endpoint(grid, goal, "Goal")
    if neighbours is None:
        neighbours = lambda cell: get_neighbors(grid, cell)
    maximum = max(map(max, cost))
    minimum_step = min(maximum - cost[r][c] for r in range(len(grid))
                       for c in range(len(grid[0])) if grid[r][c] == 1)
    initial = cost[start[0]][start[1]]
    best = {start: initial}
    parent: dict[Position, Position] = {}
    closed: set[Position] = set()
    counter = itertools.count()
    heuristic = manhattan(start, goal) * minimum_step
    frontier = [(initial + heuristic, heuristic,
                 next(counter), start, initial)]
    expanded = 0
    max_open = 1
    while frontier:
        _, _, _, current, score = heapq.heappop(frontier)
        if current in closed or score != best[current]:
            continue
        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(parent[path[-1]])
            path.reverse()
            return {
                "found": True, "path": path, "path_cost": score,
                "points": path_points(path, cost), "moves": len(path) - 1,
                "nodes_expanded": expanded, "open_size_at_goal": len(frontier),
                "max_open_size": max_open,
                "elapsed_seconds": time.perf_counter() - started,
            }
        closed.add(current)
        expanded += 1
        for neighbor in neighbours(current):
            validate_endpoint(grid, neighbor, "Neighbor")
            if manhattan(current, neighbor) != 1:
                raise ValueError("Neighbors must be four-directional adjacent cells.")
            if neighbor in closed:
                continue
            candidate = score + maximum - cost[neighbor[0]][neighbor[1]]
            if neighbor not in best or candidate < best[neighbor]:
                best[neighbor] = candidate
                parent[neighbor] = current
                heuristic = manhattan(neighbor, goal) * minimum_step
                heapq.heappush(frontier, (
                    candidate + heuristic, heuristic,
                    next(counter), neighbor, candidate,
                ))
                max_open = max(max_open, len(frontier))
    return {
        "found": False, "path": None, "path_cost": None, "points": None,
        "moves": None, "nodes_expanded": expanded, "open_size_at_goal": 0,
        "max_open_size": max_open, "elapsed_seconds": time.perf_counter() - started,
    }


# %%
"""Part 3: report formatting, file output, and a single application entry point."""


def format_report(result: dict, start: Position, goal: Position) -> str:
    lines = [f"For a start position of {start} and goal position of {goal}"]
    if result["found"]:
        lines += [f"Path found with A* algorithm: {result['path']}",
                  f"Path cost: {result['path_cost']}"]
    else:
        lines.append("No path found.")
    lines += [
        f"Space complexity of A* algorithm: {result['nodes_expanded']}",
        f"Time complexity of A* algorithm: {result['elapsed_seconds']!r}",
    ]
    return "\n".join(lines) + "\n"


def run_part3(grid: Matrix, cost: Matrix, start: Position, goal: Position,
              output_file: str | Path = OUTPUT_FILE) -> dict:
    result = astar_search(grid, cost, start, goal)
    text = format_report(result, start, goal)
    Path(output_file).write_text(text, encoding="utf-8")
    print(text, end="")
    return result


def run_part3_from_file(input_file: str | Path = INPUT_FILE,
                        output_file: str | Path = OUTPUT_FILE,
                        start: Position | None = None,
                        goal: Position | None = None) -> dict | None:
    try:
        grid, costs, start, goal = load_grid(input_file, start, goal)
        return run_part3(grid, costs, start, goal, output_file)
    except (OSError, UnicodeError, ValueError, EOFError) as error:
        print(f"Input/output error: {error}", file=sys.stderr)
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PS10: minimum converted-cost GPS route")
    parser.add_argument("--input", default=INPUT_FILE)
    parser.add_argument("--output", default=OUTPUT_FILE)
    parser.add_argument("--start", help="row,col; overrides the file")
    parser.add_argument("--goal", help="row,col; overrides the file")
    parser.add_argument("--test", action="store_true", help="run Part 4, not navigation")
    parser.add_argument("--report", default="test_report.md")
    args = parser.parse_args(argv)
    if args.test:
        return 0 if run_tests(args.report).wasSuccessful() else 1
    try:
        start = parse_position(args.start, "Start") if args.start is not None else None
        goal = parse_position(args.goal, "Goal") if args.goal is not None else None
    except ValueError as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 1
    result = run_part3_from_file(args.input, args.output, start, goal)
    return 0 if result is not None and result["found"] else 1


# %% [markdown]
# ## Part 4 - tests
#
# Tests use temporary directories, captured output, and an independent
# Bellman-Ford oracle. They never overwrite the submission input/output.
# Run `python single.py --test`, or execute the test-run cell in this notebook.
# The sample path and converted cost of 38 match the PDF. Its expansion count
# of 9 remains inconsistent with that path; actual expansions are measured.

# %%
class NavigationTests(unittest.TestCase):
    """Parser, grid model, search optimality, output, and integration tests."""

    SAMPLE_PATH = [
        (0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 4), (2, 5),
        (3, 5), (4, 5), (5, 5), (5, 6), (6, 6), (6, 7), (7, 7),
    ]

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.output = self.directory / "outputPS10.txt"
        self.grid = [[1] * 8 for _ in range(8)]
        self.costs = [[2] * 8 for _ in range(8)]

    def write_input(self, grid=None, costs=None, endpoints=True):
        grid = self.grid if grid is None else grid
        costs = self.costs if costs is None else costs
        lines = ["Transition matrix:", *map(str, grid),
                 "Cost matrix:", *map(str, costs)]
        if endpoints:
            lines += ["start: (0, 0)", "goal: (7, 7)"]
        path = self.directory / "inputPS10.txt"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def sample(self):
        # The test fixture lives outside the algorithm; it is copied from PS10.pdf.
        root = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
        return load_grid(root / INPUT_FILE)

    def assert_valid_path(self, result, grid, costs, start, goal):
        self.assertTrue(result["found"])
        path = result["path"]
        self.assertEqual((path[0], path[-1]), (start, goal))
        self.assertEqual(len(path), len(set(path)), "Path must not contain cycles")
        for cell in path:
            self.assertEqual(grid[cell[0]][cell[1]], 1)
        for a, b in zip(path, path[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
        maximum = max(map(max, costs))
        expected = costs[start[0]][start[1]] + sum(
            maximum - costs[r][c] for r, c in path[1:]
        )
        self.assertEqual(result["path_cost"], expected)
        self.assertEqual(path_cost(path, costs), expected)
        self.assertEqual(result["points"], sum(costs[r][c] for r, c in path))
        self.assertEqual(result["moves"], len(path) - 1)

    @staticmethod
    def oracle(grid, costs, start, goal):
        """Independent Bellman-Ford relaxation; no A* heap or heuristic."""
        rows, cols = len(grid), len(grid[0])
        maximum = max(map(max, costs))
        distance = {start: costs[start[0]][start[1]]}
        for _ in range(rows * cols - 1):
            changed = False
            for row in range(rows):
                for col in range(cols):
                    if (row, col) not in distance:
                        continue
                    for dr, dc in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                        nr, nc = row + dr, col + dc
                        if not (0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1):
                            continue
                        neighbor = (nr, nc)
                        candidate = distance[(row, col)] + maximum - costs[nr][nc]
                        if neighbor not in distance or candidate < distance[neighbor]:
                            distance[neighbor] = candidate
                            changed = True
            if not changed:
                break
        return distance.get(goal)

    def test_pdf_sample_path_and_actual_points(self):
        """Reproduce the PDF path and converted cost 38; raw points remain 42."""
        grid, costs, start, goal = self.sample()
        result = astar_search(grid, costs, start, goal)
        self.assertEqual(result["path"], self.SAMPLE_PATH)
        self.assertEqual(result["path_cost"], 38)
        self.assertEqual(result["points"], 42)
        self.assertEqual(self.oracle(grid, costs, start, goal), 38)
        self.assert_valid_path(result, grid, costs, start, goal)

    def test_expansions_are_real_neighbor_enumerations(self):
        """Instrument expansions independently, excluding the unexpanded goal."""
        grid, costs, start, goal = self.sample()
        calls = []

        def neighbors(cell):
            calls.append(cell)
            return get_neighbors(grid, cell)

        result = astar_search(grid, costs, start, goal, neighbours=neighbors)
        self.assertEqual(result["nodes_expanded"], len(calls))
        self.assertEqual(len(calls), len(set(calls)))
        self.assertNotIn(goal, calls)
        self.assertGreaterEqual(len(calls), 14)

    def test_pdf_headings_optional_endpoints_and_bom(self):
        path = self.write_input(endpoints=False)
        path.write_text("\ufeff" + path.read_text(encoding="utf-8"), encoding="utf-8")
        with patch("builtins.input", side_effect=["0,0", "(7,7)"]) as prompt:
            grid, costs, start, goal = load_grid(path)
        self.assertEqual((grid, costs), (self.grid, self.costs))
        self.assertEqual((start, goal), ((0, 0), (7, 7)))
        self.assertEqual(prompt.call_count, 2)

    def test_commented_fixture_and_inline_comments(self):
        path = self.write_input()
        text = path.read_text(encoding="utf-8").replace("Transition matrix:\n", "")
        text = "# header mentioning the cost matrix without being a marker\n" + text
        text = text.replace("Cost matrix:", "# Cost matrix: points")
        text = text.replace("start: (0, 0)", "start: (0, 0) # office")
        path.write_text(text, encoding="utf-8")
        with patch("builtins.input", side_effect=AssertionError("Unexpected prompt")):
            self.assertEqual(load_grid(path), (self.grid, self.costs, (0, 0), (7, 7)))

    def test_file_endpoints_and_explicit_overrides(self):
        path = self.write_input()
        self.assertEqual(load_grid(path)[2:], ((0, 0), (7, 7)))
        self.assertEqual(load_grid(path, (2, 3), (6, 4))[2:], ((2, 3), (6, 4)))

    def test_one_missing_endpoint_prompts_once(self):
        path = self.write_input()
        path.write_text(path.read_text().replace("goal: (7, 7)\n", ""), encoding="utf-8")
        with patch("builtins.input", return_value="6,5") as prompt:
            self.assertEqual(load_grid(path)[2:], ((0, 0), (6, 5)))
        prompt.assert_called_once()

    def test_signed_costs_preserved(self):
        self.costs[1] = [-5, -3, -1, 0, 1, 2, 5, 9]
        self.assertEqual(read_input(self.write_input())[1], self.costs)

    def test_malformed_files_rejected(self):
        original = self.write_input().read_text(encoding="utf-8")
        mutations = {
            "empty": "",
            "missing cost heading": original.replace("Cost matrix:\n", ""),
            "duplicate heading": original.replace("Cost matrix:", "Cost matrix:\nCost matrix:"),
            "reversed headings": original.replace("Transition matrix:", "Cost matrix:", 1),
            "short row": original.replace(str(self.grid[0]), "[1, 1]", 1),
            "extra row": original.replace("Cost matrix:", str(self.grid[0]) + "\nCost matrix:"),
            "missing row": original.replace(str(self.grid[0]) + "\n", "", 1),
            "syntax": original.replace(str(self.grid[0]), "[1, broken", 1),
            "unknown heading": original.replace("Cost matrix:", "Distance matrix:"),
            "duplicate start": original + "start: (1, 1)\n",
            "early endpoint": "start: (0, 0)\n" + original,
            "trailing row": original + str(self.grid[0]) + "\n",
            "invalid coordinate": original.replace("goal: (7, 7)", "goal: (7.0, 7)"),
            "out of bounds": original.replace("goal: (7, 7)", "goal: (8, 7)"),
        }
        path = self.directory / "bad.txt"
        for name, text in mutations.items():
            with self.subTest(case=name):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_problem(path)

    def test_non_integer_and_non_binary_file_values(self):
        for value in (True, 1.5, "1", None, 2, -1):
            with self.subTest(value=value):
                grid = copy.deepcopy(self.grid)
                grid[0][1] = value
                with self.assertRaises(ValueError):
                    read_problem(self.write_input(grid=grid))
        for value in (False, 2.5, "5", None):
            with self.subTest(cost=value):
                costs = copy.deepcopy(self.costs)
                costs[0][1] = value
                with self.assertRaises(ValueError):
                    read_problem(self.write_input(costs=costs))

    def test_invalid_coordinate_syntax(self):
        for text in ("", "a,b", "[0, 0]", "(0,)", "(0, 0, 0)", "(True, 0)", "(1.0, 0)"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_position(text, "Start")

    def test_invalid_api_matrices(self):
        cases = [
            ([], []), ([[]], [[]]), ([[1, 1], [1]], [[2, 2], [2]]),
            ([[1]], [[1, 2]]), ([[1]], [[2], [3]]), ([[2]], [[3]]),
            ([[True]], [[3]]), ([[1]], [[False]]), ([[1]], [[1.5]]),
            ([[1]], [[float("inf")]]), ([[1], 1], [[1], [1]]),
        ]
        for grid, costs in cases:
            with self.subTest(grid=grid, costs=costs):
                with self.assertRaises(ValueError):
                    astar_search(grid, costs, (0, 0), (0, 0))

    def test_invalid_endpoints(self):
        self.grid[1][1] = 0
        for endpoint in ((-1, 0), (8, 0), (0, 8), (1, 1), (True, 0), (0.0, 0), [0, 0], (0,)):
            for label in ("start", "goal"):
                with self.subTest(endpoint=endpoint, label=label):
                    start, goal = ((endpoint, (7, 7)) if label == "start"
                                   else ((0, 0), endpoint))
                    with self.assertRaises(ValueError):
                        astar_search(self.grid, self.costs, start, goal)

    def test_neighbors_edges_corners_and_blockades(self):
        self.grid[0][1] = 0
        self.assertEqual(get_neighbors(self.grid, (0, 0)), [(1, 0)])
        self.assertEqual(set(get_neighbors(self.grid, (7, 7))), {(6, 7), (7, 6)})
        self.assertEqual(set(get_neighbors(self.grid, (3, 3))),
                         {(3, 4), (4, 3), (3, 2), (2, 3)})

    def test_diagonal_only_connection_is_unreachable(self):
        result = astar_search([[1, 0], [0, 1]], [[5, 0], [0, 5]], (0, 0), (1, 1))
        self.assertFalse(result["found"])
        self.assertIsNone(result["path"])
        self.assertIsNone(result["path_cost"])
        self.assertEqual(result["nodes_expanded"], 1)

    def test_disconnected_grid_and_reachability(self):
        self.grid[3] = [0] * 8
        result = astar_search(self.grid, self.costs, (0, 0), (7, 7))
        self.assertFalse(is_reachable(self.grid, (0, 0), (7, 7)))
        self.assertFalse(result["found"])
        self.assertEqual(result["nodes_expanded"], 24)
        self.assertEqual(result["open_size_at_goal"], 0)
        self.assertTrue(is_reachable(self.grid, (0, 0), (2, 7)))

    def test_start_equals_goal(self):
        result = astar_search([[1]], [[-5]], (0, 0), (0, 0))
        self.assertEqual(result["path"], [(0, 0)])
        self.assertEqual(result["path_cost"], -5)
        self.assertEqual(result["nodes_expanded"], 0)
        self.assertEqual(result["moves"], 0)

    def test_converted_cost_prefers_safe_cells(self):
        grid = [[1, 1], [1, 1]]
        costs = [[0, -5], [5, 2]]
        result = astar_search(grid, costs, (0, 0), (1, 1))
        self.assertEqual(result["path"], [(0, 0), (1, 0), (1, 1)])
        self.assertEqual(result["path_cost"], 3)

    def test_converted_cost_can_prefer_longer_safe_route(self):
        grid = [[1, 1, 1], [1, 1, 1]]
        costs = [[0, -5, 0], [100, 100, 100]]
        result = astar_search(grid, costs, (0, 0), (0, 2))
        self.assertEqual(result["path"], [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2)])
        self.assertEqual(result["path_cost"], 100)

    def test_zero_cost_moves_do_not_allow_suboptimal_early_goal(self):
        """Unscaled Manhattan returns 15 here; the true converted optimum is 14."""
        grid = [[1] * 4 for _ in range(4)]
        costs = [[0, 0, 5, 0], [2, 0, 5, 0], [2, 2, 0, 5], [2, 5, 5, 0]]
        result = astar_search(grid, costs, (0, 0), (3, 3))
        self.assertEqual(result["path_cost"], 14)
        self.assertEqual(self.oracle(grid, costs, (0, 0), (3, 3)), 14)
        self.assert_valid_path(result, grid, costs, (0, 0), (3, 3))

    def test_positive_minimum_entry_cost_when_maximum_is_blocked(self):
        grid = [[1, 1, 1], [0, 0, 0]]
        costs = [[2, 1, -1], [9, 9, 9]]
        result = astar_search(grid, costs, (0, 0), (0, 2))
        self.assertEqual(result["path_cost"], 20)
        self.assert_valid_path(result, grid, costs, (0, 0), (0, 2))

    def test_negative_and_zero_rewards(self):
        for costs in ([[0, 0], [0, 0]], [[-5, -3], [-1, -5]]):
            with self.subTest(costs=costs):
                result = astar_search([[1, 1], [1, 1]], costs, (0, 0), (1, 1))
                self.assertEqual(result["path_cost"],
                                 self.oracle([[1, 1], [1, 1]], costs, (0, 0), (1, 1)))

    def test_different_rectangular_grid_and_reversed_endpoints(self):
        grid = [[1, 1, 0, 1], [0, 1, 1, 1], [1, 1, 0, 1]]
        costs = [[2, 0, 0, 5], [0, -3, 5, 2], [9, 2, 0, -5]]
        start, goal = (2, 3), (0, 0)
        result = astar_search(grid, costs, start, goal)
        self.assert_valid_path(result, grid, costs, start, goal)
        self.assertEqual(result["path_cost"],
                         self.oracle(grid, costs, start, goal))

    def test_randomized_grids_against_independent_oracle(self):
        rng = random.Random(55710)
        for index in range(120):
            rows, cols = rng.randint(2, 8), rng.randint(2, 8)
            grid = [[int(rng.random() > 0.3) for _ in range(cols)] for _ in range(rows)]
            costs = [[rng.randint(-5, 9) for _ in range(cols)] for _ in range(rows)]
            start = (rng.randrange(rows), rng.randrange(cols))
            goal = (rng.randrange(rows), rng.randrange(cols))
            grid[start[0]][start[1]] = grid[goal[0]][goal[1]] = 1
            with self.subTest(index=index, shape=(rows, cols), start=start, goal=goal):
                expected = self.oracle(grid, costs, start, goal)
                result = astar_search(grid, costs, start, goal)
                self.assertEqual(result["found"], expected is not None)
                if expected is not None:
                    self.assertEqual(result["path_cost"], expected)
                    self.assert_valid_path(result, grid, costs, start, goal)
                self.assertGreaterEqual(result["elapsed_seconds"], 0)
                self.assertLessEqual(result["nodes_expanded"], rows * cols)

    def test_search_does_not_mutate_inputs(self):
        before = copy.deepcopy((self.grid, self.costs))
        astar_search(self.grid, self.costs, (0, 0), (7, 7))
        self.assertEqual((self.grid, self.costs), before)

    def test_custom_neighbor_contract(self):
        expected = astar_search(self.grid, self.costs, (0, 0), (7, 7))
        actual = astar_search(self.grid, self.costs, (0, 0), (7, 7),
                              neighbours=lambda cell: reversed(get_neighbors(self.grid, cell)))
        self.assertEqual((actual["moves"], actual["path_cost"]),
                         (expected["moves"], expected["path_cost"]))
        for neighbor in ((1, 1), (8, 0)):
            with self.subTest(neighbor=neighbor):
                with self.assertRaises(ValueError):
                    astar_search(self.grid, self.costs, (0, 0), (7, 7),
                                 neighbours=lambda cell: [neighbor])

    def test_exact_report_text_and_file_stdout_equality(self):
        with patch("time.perf_counter", side_effect=[10.0, 10.25]):
            capture = io.StringIO()
            with redirect_stdout(capture):
                result = run_part3([[1, 1]], [[5, -3]], (0, 0), (0, 1), self.output)
        expected = (
            "For a start position of (0, 0) and goal position of (0, 1)\n"
            "Path found with A* algorithm: [(0, 0), (0, 1)]\n"
            "Path cost: 13\n"
            "Space complexity of A* algorithm: 1\n"
            "Time complexity of A* algorithm: 0.25\n"
        )
        self.assertEqual(capture.getvalue(), expected)
        self.assertEqual(self.output.read_text(encoding="utf-8"), expected)
        self.assertEqual(result["elapsed_seconds"], 0.25)

    def test_no_path_report_and_file_overwrite(self):
        self.output.write_text("OLD CONTENT", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            run_part3([[1, 0, 1]], [[5, 0, 5]], (0, 0), (0, 2), self.output)
        lines = self.output.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[:3], [
            "For a start position of (0, 0) and goal position of (0, 2)",
            "No path found.", "Space complexity of A* algorithm: 1",
        ])
        self.assertEqual(len(lines), 4)
        self.assertGreaterEqual(float(lines[-1].split(": ", 1)[1]), 0)

    def test_errors_leave_existing_output_untouched(self):
        self.output.write_text("KEEP", encoding="utf-8")
        bad = self.directory / "bad.txt"
        bad.write_text("malformed", encoding="utf-8")
        for path in (bad, self.directory / "missing.txt"):
            with self.subTest(path=path), patch("sys.stderr", new_callable=io.StringIO) as errors:
                self.assertIsNone(run_part3_from_file(path, self.output))
                self.assertIn("Input/output error:", errors.getvalue())
                self.assertEqual(self.output.read_text(encoding="utf-8"), "KEEP")

    def test_blocked_file_endpoint_rejected_without_output(self):
        self.grid[7][7] = 0
        with patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertIsNone(run_part3_from_file(self.write_input(), self.output))
        self.assertIn("blocked", errors.getvalue())
        self.assertFalse(self.output.exists())

    def test_output_write_error_is_reported(self):
        with patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertIsNone(run_part3_from_file(self.write_input(), self.directory))
        self.assertIn("Input/output error:", errors.getvalue())

    def test_invalid_file_encoding_is_reported(self):
        path = self.directory / "invalid_encoding.txt"
        path.write_bytes(b"\xff\xfeINVALID")
        with patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertIsNone(run_part3_from_file(path, self.output))
        self.assertIn("Input/output error:", errors.getvalue())
        self.assertFalse(self.output.exists())

    def test_end_to_end_different_input_and_cli_overrides(self):
        self.grid[3] = [0, 0, 0, 0, 1, 0, 0, 0]
        self.costs[2][4] = -5
        path = self.write_input()
        with redirect_stdout(io.StringIO()) as capture:
            status = main(["--input", str(path), "--output", str(self.output),
                           "--start", "6,6", "--goal", "1,2"])
        self.assertEqual(status, 0)
        self.assertEqual(capture.getvalue(), self.output.read_text(encoding="utf-8"))
        lines = capture.getvalue().splitlines()
        self.assertEqual(lines[0], "For a start position of (6, 6) and goal position of (1, 2)")
        expected = self.oracle(self.grid, self.costs, (6, 6), (1, 2))
        self.assertEqual(int(lines[2].split(": ")[1]), expected)
        self.assertEqual(len(lines), 5, "No diagnostic/debug lines are allowed")

    def test_cli_invalid_coordinates_and_no_path_status(self):
        with patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(main(["--start", "bad"]), 1)
        self.grid[3] = [0] * 8
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--input", str(self.write_input()),
                                   "--output", str(self.output)]), 1)

    def test_eof_during_prompt_is_explicit(self):
        with patch("builtins.input", side_effect=EOFError("No coordinates supplied")):
            with patch("sys.stderr", new_callable=io.StringIO) as errors:
                self.assertIsNone(run_part3_from_file(self.write_input(endpoints=False), self.output))
        self.assertIn("No coordinates supplied", errors.getvalue())
        self.assertFalse(self.output.exists())


def run_tests(report_file: str | Path = "test_report.md") -> unittest.TestResult:
    """Persist real test output and the unresolved PDF acceptance discrepancies."""
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(NavigationTests)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    details = re.sub(r"\x1b\[[0-9;]*m", "", stream.getvalue())
    status = "PASS" if result.wasSuccessful() else "FAIL"
    report = (
        "# PS10 Part 4 - Test report\n\n"
        f"Status: **{status}**. Tests run: {result.testsRun}; "
        f"failures: {len(result.failures)}; errors: {len(result.errors)}.\n\n"
        "## Scope\n\n"
        "- PDF input syntax, commented fixture syntax, BOM, signed points, file/CLI/prompt endpoints.\n"
        "- Malformed rows/headings/files, types, matrix shapes, blocked/out-of-range endpoints.\n"
        "- Four-directional movement, disconnected grids, identical endpoints, negative/zero points.\n"
        "- Part 2's converted-cost objective, safe detours, rectangular/reversed routes, non-mutation.\n"
        "- Zero-cost heuristic regression and a positive minimum entry-cost case.\n"
        "- 120 seeded random grids compared with independent Bellman-Ford relaxation.\n"
        "- Actual expansion instrumentation, exact deterministic output, real nonnegative timing.\n"
        "- File/stdout equality, overwrite, I/O errors, CLI errors, alternate 8x8 evaluation input.\n\n"
        "## PDF acceptance discrepancies (not claimed as passing)\n\n"
        "The PDF sample path and converted cost **38** are reproduced exactly, using "
        "`start_points + sum(max_points - entered_cell_points)` as in Part 2. "
        "Raw points (42 including start, 37 excluding start) are a different measure. "
        "The corrected admissible heuristic yields **36** actual expansions on this sample "
        "(the original Part 2 code yields 33, not the PDF's 9). "
        "A 14-move path requires at least 14 expansions, "
        "so **9 cannot be its nodes-expanded count**. The tests verify actual points and "
        "independently count expansions; neither value is hard-coded into the solver. "
        "The points-to-cost transformation is the group's chosen convention; the PDF does not "
        "explicitly define it. The original unscaled Manhattan heuristic can return suboptimal "
        "costs on other inputs; the integrated implementation scales it by minimum entry cost, "
        "which is zero on this sample. Time is measured, not matched to the PDF's sample runtime. "
        "Seek instructor clarification before claiming exact PDF numeric compliance.\n\n"
        "## Reproduce\n\n"
        "Run `python single.py --test` from this directory, or run the notebook's test cell. "
        "Temporary test inputs/outputs are automatically removed. Submission input/output are untouched.\n\n"
        "## Executed tests\n\n```text\n" + details + "```\n"
    )
    Path(report_file).write_text(report, encoding="utf-8")
    print(details, end="")
    return result


# %% [markdown]
# ## Execute tests (not part of the navigation program's normal output)
# The notebook runs this cell explicitly; the Python CLI uses `--test`.

# %%
if __name__ == "__main__" and "ipykernel" in sys.modules:
    test_result = run_tests()
    if not test_result.wasSuccessful():
        raise AssertionError("Part 4 failed; see test_report.md.")


# %% [markdown]
# ## Run navigation
# Run from this folder with inputPS10.txt present. Missing endpoints are prompted.
# In Colab, upload inputPS10.txt through the Files panel first; there is no
# Colab-only import or upload side effect in the implementation.
# `python single.py --input inputPS10.txt --output outputPS10.txt`

# %%
if __name__ == "__main__":
    if "ipykernel" in sys.modules:
        navigation_result = run_part3_from_file()
        if navigation_result is None:
            raise RuntimeError("Navigation failed; see the error above.")
    else:
        raise SystemExit(main())
