"""Persistent input/output comparisons for the original, unmodified Part 2."""

import copy
import hashlib
import io
import json
import math
from pathlib import Path
import re
import runpy
import subprocess
import sys
import unittest
from contextlib import redirect_stdout

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TARGET = ROOT / "Part2_AStar" / "ps10_part2_astar.py"
SPECS = sorted((HERE / "expected").glob("*.json"))
ACTUAL = HERE / "actual"


def oracle_cost(grid, costs, start, goal):
    """Bellman-Ford oracle: independent of the target's heap and heuristic."""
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
                    candidate = distance[(row, col)] + maximum - costs[nr][nc]
                    if (nr, nc) not in distance or candidate < distance[(nr, nc)]:
                        distance[(nr, nc)] = candidate
                        changed = True
        if not changed:
            break
    return distance.get(goal)


class Part2FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.implementation = runpy.run_path(str(TARGET), run_name="part2_fixture_target")
        cls.source_hash = hashlib.sha256(TARGET.read_bytes()).hexdigest()
        ACTUAL.mkdir(exist_ok=True)

    def observe_api(self, spec):
        trace = []
        stdout = io.StringIO()
        observed = {"expansion_trace": trace}
        try:
            with redirect_stdout(stdout):
                grid, costs, start, goal = self.implementation["_load_sample_input"](
                    HERE / "inputs" / spec["input"]
                )
                before = copy.deepcopy((grid, costs))

                def neighbors(cell):
                    trace.append(cell)
                    return self.implementation["default_neighbours"](grid, cell)

                result = self.implementation["astar_search"](
                    grid, costs, start, goal, neighbours=neighbors
                )
                observed["result"] = result
                observed["inputs_unchanged"] = before == (grid, costs)
                if "error_types" not in spec["expected"]:
                    observed["oracle_cost"] = oracle_cost(grid, costs, start, goal)
                    observed["start"] = start
                    observed["goal"] = goal
                    observed["grid"] = grid
                    observed["costs"] = costs
        except (ValueError, SyntaxError, OSError, IndexError, TypeError) as error:
            observed["error"] = {"type": type(error).__name__, "message": str(error)}
        observed["stdout"] = stdout.getvalue()
        return json.loads(json.dumps(observed))

    def observe_cli(self, spec):
        process = subprocess.run(
            [sys.executable, str(TARGET), str(HERE / "inputs" / spec["input"])],
            cwd=ROOT, capture_output=True, text=True, timeout=15,
        )
        observed = {
            "returncode": process.returncode,
            "stdout": process.stdout,
            "stderr": process.stderr,
        }
        timing = re.search(r"^Time complexity of A\* algorithm: (.+)$",
                           process.stdout, re.M)
        if timing:
            observed["elapsed_seconds"] = float(timing.group(1))
            observed["normalized_stdout"] = (
                process.stdout[:timing.start(1)] + "<ELAPSED_SECONDS>"
                + process.stdout[timing.end(1):]
            )
        (ACTUAL / "sample_cli.txt").write_text(process.stdout, encoding="utf-8")
        return observed

    def validate_api(self, expected, observed):
        if "error_types" in expected:
            self.assertIn("error", observed,
                          f"Expected {expected['error_types']}; input was accepted: {observed.get('result')}")
            self.assertIn(observed["error"]["type"], expected["error_types"])
            if "error_contains" in expected:
                self.assertIn(expected["error_contains"], observed["error"]["message"])
            return
        self.assertNotIn("error", observed, f"Unexpected error: {observed.get('error')}")
        result = observed["result"]
        for key, value in expected.items():
            self.assertIn(key, result)
            self.assertEqual(result[key], value, f"{key}: expected {value!r}, actual {result[key]!r}")
        self.assertEqual(result["path_cost"], observed["oracle_cost"],
                         "Returned cost differs from independent Bellman-Ford optimum")
        self.assertIs(type(result["found"]), bool)
        for field in ("nodes_expanded", "open_size_at_goal", "max_open_size"):
            self.assertIs(type(result[field]), int)
            self.assertGreaterEqual(result[field], 0)
        elapsed = result["elapsed_seconds"]
        self.assertIsInstance(elapsed, (int, float))
        self.assertTrue(math.isfinite(elapsed) and elapsed >= 0)
        self.assertTrue(observed["inputs_unchanged"])
        self.assertEqual(observed["stdout"], "", "The core API must not print diagnostics")
        trace = [tuple(cell) for cell in observed["expansion_trace"]]
        self.assertEqual(result["nodes_expanded"], len(trace))
        self.assertEqual(len(trace), len(set(trace)), "A node was expanded more than once")
        if not result["found"]:
            self.assertIsNone(result["path"])
            self.assertIsNone(result["points"])
            return
        path = result["path"]
        self.assertTrue(path)
        self.assertEqual((path[0], path[-1]), (observed["start"], observed["goal"]))
        self.assertNotIn(tuple(observed["goal"]), trace, "Goal is popped, not expanded")
        self.assertEqual(len(path), len({tuple(cell) for cell in path}))
        grid, costs = observed["grid"], observed["costs"]
        for row, col in path:
            self.assertTrue(0 <= row < len(grid) and 0 <= col < len(grid[0]))
            self.assertEqual(grid[row][col], 1)
        for a, b in zip(path, path[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
        maximum = max(map(max, costs))
        converted = costs[path[0][0]][path[0][1]] + sum(
            maximum - costs[r][c] for r, c in path[1:]
        )
        self.assertEqual(result["path_cost"], converted)
        self.assertEqual(result["points"], sum(costs[r][c] for r, c in path))
        self.assertEqual(self.implementation["path_cost"](path, costs), converted)

    def check_fixture(self, spec_path):
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        record = {
            "case": spec_path.stem,
            "description": spec["description"],
            "implementation": str(TARGET.relative_to(ROOT)),
            "implementation_sha256": self.source_hash,
            "input": spec["input"],
            "expected": spec["expected"],
        }
        observed = (self.observe_cli(spec) if spec.get("mode") == "cli"
                    else self.observe_api(spec))
        record["observed"] = observed
        try:
            if spec.get("mode") == "cli":
                expected = spec["expected"]
                self.assertEqual(observed["returncode"], expected["returncode"])
                self.assertEqual(observed["stderr"], expected["stderr"])
                self.assertIn("elapsed_seconds", observed)
                self.assertTrue(math.isfinite(observed["elapsed_seconds"])
                                and observed["elapsed_seconds"] >= 0)
                template = (HERE / "expected" / expected["stdout_template"]).read_text(
                    encoding="utf-8"
                )
                self.assertMultiLineEqual(observed["normalized_stdout"], template)
            else:
                self.validate_api(spec["expected"], observed)
        except AssertionError as error:
            record["status"] = "FAIL"
            record["mismatch"] = str(error)
            raise
        else:
            record["status"] = "PASS"
        finally:
            (ACTUAL / spec_path.name).write_text(
                json.dumps(record, indent=2) + "\n", encoding="utf-8"
            )


def fixture_test(spec_path):
    def test(self):
        self.check_fixture(spec_path)
    test.__doc__ = json.loads(spec_path.read_text(encoding="utf-8"))["description"]
    return test


for spec_path in SPECS:
    setattr(Part2FixtureTests, f"test_{spec_path.stem}", fixture_test(spec_path))


def write_report(result, runner_output):
    passed = result.testsRun - len(result.failures) - len(result.errors)
    lines = [
        "# Original Part 2 - persistent fixture validation",
        "",
        f"Target: `{TARGET.relative_to(ROOT)}` (not the integrated notebook/export).",
        f"SHA-256: `{Part2FixtureTests.source_hash}`",
        f"Python: {sys.version.split()[0]}",
        "",
        f"**{result.testsRun} cases: {passed} passed, {len(result.failures)} failed, "
        f"{len(result.errors)} execution errors.**",
        "",
        "Expected files are independent, fixed assertions, not snapshots of whatever the target returns. "
        "Valid API costs are also compared with an independent Bellman-Ford oracle. "
        "Timing is required to be finite and nonnegative; exact elapsed values are not compared.",
        "",
        "## Results",
        "",
        "| Case | Result | Expected | Observed |",
        "|---|---|---|---|",
    ]
    for spec_path in SPECS:
        record = json.loads((ACTUAL / spec_path.name).read_text(encoding="utf-8"))
        expected = record["expected"]
        observed = record["observed"]
        if "error_types" in expected:
            want = " / ".join(expected["error_types"])
        elif "stdout_template" in expected:
            want = "PDF five-line output, cost 38, expansions 9"
        else:
            want = f"found={expected['found']}, cost={expected.get('path_cost')}"
        if "error" in observed:
            got = f"{observed['error']['type']}: {observed['error']['message']}"
        elif "result" in observed:
            actual = observed["result"]
            got = f"found={actual['found']}, cost={actual['path_cost']}, expanded={actual['nodes_expanded']}"
        else:
            got = "See captured CLI stdout and diff"
        got = got.replace("|", "\\|").replace("\n", " ")
        name = spec_path.stem
        lines.append(f"| [{name}](actual/{name}.json) | {record['status']} | {want} | {got} |")
    lines += [
        "",
        "## Interpretation",
        "",
        "- `sample` freezes the original API baseline: exact PDF path/cost38, "
        "33 actual expansions, raw points42. It does **not** assert that 33 equals the PDF's 9.",
        "- `sample_cli` separately checks the actual PDF output contract, including 9. "
        "Its count discrepancy is a reference ambiguity: a 14-move path needs at least "
        "14 expansions. Missing header and extra diagnostic lines are separate formatting issues.",
        "- `heuristic_counterexample` checks optimality: the expected converted cost is 14, "
        "not the original implementation's suboptimal 15.",
        "- `pdf_headings` checks the standalone fixture loader, not the A* search core. "
        "Small maps intentionally exercise the core's documented arbitrary-grid API.",
        "- Invalid-value/shape/coordinate expectations test robust input validation. "
        "No failures are skipped or marked expected; a mismatch makes the runner exit with status 1.",
        "- The implementation under test has not been modified. "
        "These results are separate from the integrated solver's passing internal suite.",
        "",
        "## Detailed execution",
        "",
        "```text",
        runner_output.rstrip(),
        "```",
        "",
    ]
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Part2FixtureTests)
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    details = re.sub(r"\x1b\[[0-9;]*m", "", stream.getvalue())
    write_report(result, details)
    print(details, end="")
    print(f"Expected/actual comparisons: {HERE / 'REPORT.md'}")
    raise SystemExit(0 if result.wasSuccessful() else 1)
