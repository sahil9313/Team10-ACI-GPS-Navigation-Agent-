# Original Part 2 - persistent fixture validation

Target: `Part2_AStar\ps10_part2_astar.py` (not the integrated notebook/export).
SHA-256: `4e8194b973a9ee4e5468e460a5de2071b117dbb0eb1edf1b716e3a4062a822d7`
Python: 3.14.4

**23 cases: 16 passed, 7 failed, 0 execution errors.**

Expected files are independent, fixed assertions, not snapshots of whatever the target returns. Valid API costs are also compared with an independent Bellman-Ford oracle. Timing is required to be finite and nonnegative; exact elapsed values are not compared.

## Results

| Case | Result | Expected | Observed |
|---|---|---|---|
| [alternate_8x8](actual/alternate_8x8.json) | PASS | found=True, cost=2 | found=True, cost=2, expanded=9 |
| [blocked_goal](actual/blocked_goal.json) | PASS | ValueError | ValueError: goal (1, 1) lies on a blockade cell (transition value 0) - the agent cannot start from or reach a blockade |
| [blocked_start](actual/blocked_start.json) | PASS | ValueError | ValueError: start (0, 0) lies on a blockade cell (transition value 0) - the agent cannot start from or reach a blockade |
| [boolean_endpoint](actual/boolean_endpoint.json) | FAIL | ValueError | found=True, cost=2, expanded=1 |
| [corridor](actual/corridor.json) | PASS | found=True, cost=16 | found=True, cost=16, expanded=3 |
| [diagonal_only](actual/diagonal_only.json) | PASS | found=False, cost=None | found=False, cost=None, expanded=1 |
| [disconnected](actual/disconnected.json) | PASS | found=False, cost=None | found=False, cost=None, expanded=3 |
| [heuristic_counterexample](actual/heuristic_counterexample.json) | FAIL | found=True, cost=14 | found=True, cost=15, expanded=15 |
| [malformed_row](actual/malformed_row.json) | PASS | ValueError / SyntaxError | SyntaxError: '[' was never closed (<unknown>, line 1) |
| [missing_cost_matrix](actual/missing_cost_matrix.json) | PASS | ValueError | ValueError: sample input must contain both a transition matrix and a cost matrix |
| [missing_file](actual/missing_file.json) | PASS | FileNotFoundError | FileNotFoundError: [Errno 2] No such file or directory: 'D:\\BITS_WILP\\Sem 2\\ACI\\Asg - 1\\Team10-ACI-GPS-Navigation-Agent-\\tests\\inputs\\intentionally_missing.txt' |
| [negative_points](actual/negative_points.json) | PASS | found=True, cost=-1 | found=True, cost=-1, expanded=3 |
| [nonbinary_transition](actual/nonbinary_transition.json) | FAIL | ValueError | found=True, cost=8, expanded=2 |
| [noninteger_cost](actual/noninteger_cost.json) | FAIL | ValueError | found=True, cost=5, expanded=2 |
| [out_of_bounds](actual/out_of_bounds.json) | PASS | ValueError | ValueError: start (-1, 0) is outside the 2x2 grid |
| [pdf_headings](actual/pdf_headings.json) | FAIL | found=True, cost=8 | ValueError: unrecognised line in sample input: 'Transition matrix:\n' |
| [ragged_matrices](actual/ragged_matrices.json) | FAIL | ValueError | found=True, cost=8, expanded=1 |
| [safe_detour](actual/safe_detour.json) | PASS | found=True, cost=5 | found=True, cost=5, expanded=4 |
| [sample](actual/sample.json) | PASS | found=True, cost=38 | found=True, cost=38, expanded=33 |
| [sample_cli](actual/sample_cli.json) | FAIL | PDF five-line output, cost 38, expansions 9 | See captured CLI stdout and diff |
| [shape_mismatch](actual/shape_mismatch.json) | PASS | ValueError | ValueError: cost matrix row 0 has length 1, grid row has length 2 |
| [start_equals_goal](actual/start_equals_goal.json) | PASS | found=True, cost=-5 | found=True, cost=-5, expanded=0 |
| [zero_points](actual/zero_points.json) | PASS | found=True, cost=0 | found=True, cost=0, expanded=2 |

## Interpretation

- `sample` freezes the original API baseline: exact PDF path/cost38, 33 actual expansions, raw points42. It does **not** assert that 33 equals the PDF's 9.
- `sample_cli` separately checks the actual PDF output contract, including 9. Its count discrepancy is a reference ambiguity: a 14-move path needs at least 14 expansions. Missing header and extra diagnostic lines are separate formatting issues.
- `heuristic_counterexample` checks optimality: the expected converted cost is 14, not the original implementation's suboptimal 15.
- `pdf_headings` checks the standalone fixture loader, not the A* search core. Small maps intentionally exercise the core's documented arbitrary-grid API.
- Invalid-value/shape/coordinate expectations test robust input validation. No failures are skipped or marked expected; a mismatch makes the runner exit with status 1.
- The implementation under test has not been modified. These results are separate from the integrated solver's passing internal suite.

## Detailed execution

```text
test_alternate_8x8 (__main__.Part2FixtureTests.test_alternate_8x8)
Different 8x8 map, reversed-direction endpoints, unique nine-move corridor: no sample hard-coding. ... ok
test_blocked_goal (__main__.Part2FixtureTests.test_blocked_goal)
Reject a goal cell on a blockade. ... ok
test_blocked_start (__main__.Part2FixtureTests.test_blocked_start)
Reject a start cell on a blockade. ... ok
test_boolean_endpoint (__main__.Part2FixtureTests.test_boolean_endpoint)
Reject boolean coordinates; bool is an int subclass but is not a valid row index in the input contract. ... FAIL
test_corridor (__main__.Part2FixtureTests.test_corridor)
Unique 1x4 path: converted cost 5 + 3 + 8 + 0 = 16; raw points 9. ... ok
test_diagonal_only (__main__.Part2FixtureTests.test_diagonal_only)
Diagonal contact is not connectivity; only the start is expanded. ... ok
test_disconnected (__main__.Part2FixtureTests.test_disconnected)
A blocked column separates valid endpoints; exhaust exactly three reachable cells. ... ok
test_heuristic_counterexample (__main__.Part2FixtureTests.test_heuristic_counterexample)
Independent converted-cost optimum is 14; unscaled Manhattan prematurely returns a cost-15 route. ... FAIL
test_malformed_row (__main__.Part2FixtureTests.test_malformed_row)
Malformed Python-list syntax must be rejected, never evaluated as executable code. ... ok
test_missing_cost_matrix (__main__.Part2FixtureTests.test_missing_cost_matrix)
Reject files with no cost matrix or boundary marker. ... ok
test_missing_file (__main__.Part2FixtureTests.test_missing_file)
An intentionally absent input file must raise FileNotFoundError. ... ok
test_negative_points (__main__.Part2FixtureTests.test_negative_points)
All-negative scores: M=-1; best converted total is -5 + 0 + 4 = -1. ... ok
test_nonbinary_transition (__main__.Part2FixtureTests.test_nonbinary_transition)
Reject a transition value of 2 even if a route exists around it. ... FAIL
test_noninteger_cost (__main__.Part2FixtureTests.test_noninteger_cost)
Reject float points; the assignment's matrices contain integer scores. ... FAIL
test_out_of_bounds (__main__.Part2FixtureTests.test_out_of_bounds)
Reject negative coordinates rather than using Python's negative indexing. ... ok
test_pdf_headings (__main__.Part2FixtureTests.test_pdf_headings)
The standalone loader should accept literal PDF matrix headings; this is a loader-contract check, not an A* core check. ... FAIL
test_ragged_matrices (__main__.Part2FixtureTests.test_ragged_matrices)
Matching ragged row lengths still do not define a rectangular grid; reject before traversal. ... FAIL
test_safe_detour (__main__.Part2FixtureTests.test_safe_detour)
The four-move safe detour costs 5, beating the two-move route costing 15. ... ok
test_sample (__main__.Part2FixtureTests.test_sample)
Original Part 2 API baseline: exact PDF path/cost; its measured expansion count is 33, not the PDF's 9. ... ok
test_sample_cli (__main__.Part2FixtureTests.test_sample_cli)
Strict PDF output contract: five report lines, cost 38, PDF expansion value 9, no diagnostics; elapsed seconds are variable. ... FAIL
test_shape_mismatch (__main__.Part2FixtureTests.test_shape_mismatch)
Transition and cost matrices must have identical shapes. ... ok
test_start_equals_goal (__main__.Part2FixtureTests.test_start_equals_goal)
No moves: preserve the start-point offset of -5 and expand no nodes. ... ok
test_zero_points (__main__.Part2FixtureTests.test_zero_points)
Zero-cost edges and cycles must terminate with a valid zero-cost path. ... ok

======================================================================
FAIL: test_boolean_endpoint (__main__.Part2FixtureTests.test_boolean_endpoint)
Reject boolean coordinates; bool is an int subclass but is not a valid row index in the input contract.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 182, in check_fixture
    self.validate_api(spec["expected"], observed)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 108, in validate_api
    self.assertIn("error", observed,
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
                  f"Expected {expected['error_types']}; input was accepted: {observed.get('result')}")
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'error' not found in {'expansion_trace': [[True, 0]], 'result': {'found': True, 'path': [[True, 0], [1, 1]], 'path_cost': 2, 'points': 7, 'nodes_expanded': 1, 'open_size_at_goal': 1, 'max_open_size': 2, 'elapsed_seconds': 2.02999945031479e-05}, 'inputs_unchanged': True, 'stdout': ''} : Expected ['ValueError']; input was accepted: {'found': True, 'path': [[True, 0], [1, 1]], 'path_cost': 2, 'points': 7, 'nodes_expanded': 1, 'open_size_at_goal': 1, 'max_open_size': 2, 'elapsed_seconds': 2.02999945031479e-05}

======================================================================
FAIL: test_heuristic_counterexample (__main__.Part2FixtureTests.test_heuristic_counterexample)
Independent converted-cost optimum is 14; unscaled Manhattan prematurely returns a cost-15 route.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 182, in check_fixture
    self.validate_api(spec["expected"], observed)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 118, in validate_api
    self.assertEqual(result[key], value, f"{key}: expected {value!r}, actual {result[key]!r}")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 15 != 14 : path_cost: expected 14, actual 15

======================================================================
FAIL: test_nonbinary_transition (__main__.Part2FixtureTests.test_nonbinary_transition)
Reject a transition value of 2 even if a route exists around it.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 182, in check_fixture
    self.validate_api(spec["expected"], observed)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 108, in validate_api
    self.assertIn("error", observed,
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
                  f"Expected {expected['error_types']}; input was accepted: {observed.get('result')}")
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'error' not found in {'expansion_trace': [[0, 0], [1, 0]], 'result': {'found': True, 'path': [[0, 0], [1, 0], [1, 1]], 'path_cost': 8, 'points': 12, 'nodes_expanded': 2, 'open_size_at_goal': 0, 'max_open_size': 1, 'elapsed_seconds': 1.3899989426136017e-05}, 'inputs_unchanged': True, 'stdout': ''} : Expected ['ValueError']; input was accepted: {'found': True, 'path': [[0, 0], [1, 0], [1, 1]], 'path_cost': 8, 'points': 12, 'nodes_expanded': 2, 'open_size_at_goal': 0, 'max_open_size': 1, 'elapsed_seconds': 1.3899989426136017e-05}

======================================================================
FAIL: test_noninteger_cost (__main__.Part2FixtureTests.test_noninteger_cost)
Reject float points; the assignment's matrices contain integer scores.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 182, in check_fixture
    self.validate_api(spec["expected"], observed)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 108, in validate_api
    self.assertIn("error", observed,
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
                  f"Expected {expected['error_types']}; input was accepted: {observed.get('result')}")
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'error' not found in {'expansion_trace': [[0, 0], [1, 0]], 'result': {'found': True, 'path': [[0, 0], [1, 0], [1, 1]], 'path_cost': 5, 'points': 15, 'nodes_expanded': 2, 'open_size_at_goal': 1, 'max_open_size': 2, 'elapsed_seconds': 1.750000228639692e-05}, 'inputs_unchanged': True, 'stdout': ''} : Expected ['ValueError']; input was accepted: {'found': True, 'path': [[0, 0], [1, 0], [1, 1]], 'path_cost': 5, 'points': 15, 'nodes_expanded': 2, 'open_size_at_goal': 1, 'max_open_size': 2, 'elapsed_seconds': 1.750000228639692e-05}

======================================================================
FAIL: test_pdf_headings (__main__.Part2FixtureTests.test_pdf_headings)
The standalone loader should accept literal PDF matrix headings; this is a loader-contract check, not an A* core check.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 182, in check_fixture
    self.validate_api(spec["expected"], observed)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 114, in validate_api
    self.assertNotIn("error", observed, f"Unexpected error: {observed.get('error')}")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'error' unexpectedly found in {'expansion_trace': [], 'error': {'type': 'ValueError', 'message': "unrecognised line in sample input: 'Transition matrix:\\n'"}, 'stdout': ''} : Unexpected error: {'type': 'ValueError', 'message': "unrecognised line in sample input: 'Transition matrix:\\n'"}

======================================================================
FAIL: test_ragged_matrices (__main__.Part2FixtureTests.test_ragged_matrices)
Matching ragged row lengths still do not define a rectangular grid; reject before traversal.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 182, in check_fixture
    self.validate_api(spec["expected"], observed)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 108, in validate_api
    self.assertIn("error", observed,
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
                  f"Expected {expected['error_types']}; input was accepted: {observed.get('result')}")
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'error' not found in {'expansion_trace': [[0, 0]], 'result': {'found': True, 'path': [[0, 0], [1, 0]], 'path_cost': 8, 'points': 7, 'nodes_expanded': 1, 'open_size_at_goal': 1, 'max_open_size': 2, 'elapsed_seconds': 1.3500000932253897e-05}, 'inputs_unchanged': True, 'stdout': ''} : Expected ['ValueError']; input was accepted: {'found': True, 'path': [[0, 0], [1, 0]], 'path_cost': 8, 'points': 7, 'nodes_expanded': 1, 'open_size_at_goal': 1, 'max_open_size': 2, 'elapsed_seconds': 1.3500000932253897e-05}

======================================================================
FAIL: test_sample_cli (__main__.Part2FixtureTests.test_sample_cli)
Strict PDF output contract: five report lines, cost 38, PDF expansion value 9, no diagnostics; elapsed seconds are variable.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 197, in test
    self.check_fixture(spec_path)
    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\BITS_WILP\Sem 2\ACI\Asg - 1\Team10-ACI-GPS-Navigation-Agent-\tests\test_part2_astar.py", line 180, in check_fixture
    self.assertMultiLineEqual(observed["normalized_stdout"], template)
    ~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'Path found with A* algorithm: [(0, 0), (0[356 chars]10\n' != 'For a start position of (0, 0) and goal p[271 chars]S>\n'
+ For a start position of (0, 0) and goal position of (7, 7)
  Path found with A* algorithm: [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 4), (2, 5), (3, 5), (4, 5), (5, 5), (5, 6), (6, 6), (6, 7), (7, 7)]
  Path cost: 38
- Space complexity of A* algorithm: 33
?                                   ^^
+ Space complexity of A* algorithm: 9
?                                   ^
  Time complexity of A* algorithm: <ELAPSED_SECONDS>
- --- diagnostics (Part 2 only) ---
- Raw points total along the path: 42
- Open list size when the goal was popped: 7
- Maximum open list size: 10


----------------------------------------------------------------------
Ran 23 tests in 0.158s

FAILED (failures=7)
```
