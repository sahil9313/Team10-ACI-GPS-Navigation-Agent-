# PS10 - GPS Navigation Agent, Group G010
# Navigation-only submission export. Development tests remain outside this file.
# Run: python single.py --input inputPS10.txt --output outputPS10.txt

"""Part 1: input parsing, validation, and four-directional grid model."""

import argparse
import ast
from collections import deque
import heapq
import itertools
from pathlib import Path
import re
import sys
import time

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
    args = parser.parse_args(argv)
    try:
        start = parse_position(args.start, "Start") if args.start is not None else None
        goal = parse_position(args.goal, "Goal") if args.goal is not None else None
    except ValueError as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 1
    result = run_part3_from_file(args.input, args.output, start, goal)
    return 0 if result is not None and result["found"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
