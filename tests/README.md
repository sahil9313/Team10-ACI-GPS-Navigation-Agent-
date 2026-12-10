# Persistent Part 2 test fixtures

This suite targets **`Part2_AStar/ps10_part2_astar.py`**, the implementation
tagged in the request, without modifying it. It is separate from the internal
tests in `single.py` / `single.ipynb`.

## Run

From the project directory:

```powershell
python .\tests\test_part2_astar.py
```

Only Python's standard library is required. Any mismatch causes exit status 1.
These are real failures, not skipped tests or `expectedFailure` annotations.

## Executed result

**23 cases: 16 passed, 7 failed.** The original solver was left unchanged.
See [REPORT.md](REPORT.md) and each case's actual JSON for the evidence.

- Optimality: returned cost15 where the independently verified optimum is14.
- Validation: accepted boolean coordinates, nonbinary transitions,
  noninteger costs, and ragged matrices.
- Loader: rejected literal PDF matrix headings.
- CLI: omitted the start/goal header, printed diagnostics, and reported
  33 expansions rather than the PDF's9. The 9 remains a reference ambiguity,
  not a valid expansion count for the sample's 14-move path.

## Files and output matching

- [inputs/](inputs/): readable transition/cost matrices and start/goal fixtures.
- [expected/](expected/): hand-specified JSON assertions, descriptions, and
  the PDF CLI output template.
- [actual/](actual/): regenerated per-case JSON observations, expected values,
  pass/fail results, mismatch details, errors, path data, timings, input
  non-mutation checks, and independently recorded expansion traces.
- [actual/sample_cli.txt](actual/sample_cli.txt): unmodified captured CLI output.
- [REPORT.md](REPORT.md): generated case-by-case comparison and failure details.

Each expected JSON file names its input. Expected result keys are compared
exactly; unspecified route choices are allowed when multiple optimal routes
exist. Valid successful paths are additionally checked for endpoints, bounds,
blockades, cycles, legal four-directional moves, converted cost, raw points,
finite nonnegative timing, and truthful expansion counts. An independent
Bellman-Ford implementation checks optimal converted costs and reachability.
Expected outputs are never regenerated from actual outputs.

The CLI template replaces only measured seconds with `<ELAPSED_SECONDS>`.
All other output, including line order and diagnostics, is compared exactly.
Per-case JSON records identify the target's source SHA-256 for reproducibility.
Input and expected fixtures are never overwritten by the runner. Actual
outputs and the report are updated; submission input/output are untouched.

## Coverage and expected-value reasoning

| Case(s) | Reasoning |
|---|---|
| `sample` | Official map and path; converted cost `5 + 33 = 38`, raw points42, original expansion baseline33 |
| `sample_cli` | PDF five-line report with cost38 and expansion value9; this deliberately exposes the unresolved reference discrepancy |
| `start_equals_goal` | No entered cells; converted cost equals initial start points, zero expansions |
| `corridor` | Unique path, `5 + (5-2) + (5-(-3)) + (5-5) = 16` |
| `safe_detour` | Longer zero-entry-cost safe detour totals5; the short route totals15 |
| `negative_points` | `M=-1`; optimal converted total `-5 + 0 + 4 = -1` |
| `zero_points` | All entry costs zero; algorithm must terminate without cycling |
| `alternate_8x8` | Non-sample map/start/goal; nine moves, constant points2, converted total2 |
| `disconnected`, `diagonal_only` | Reachable components of three and one cells respectively; no path |
| `blocked_start`, `blocked_goal`, `out_of_bounds`, `boolean_endpoint` | Invalid endpoint rejection |
| `shape_mismatch`, `ragged_matrices` | Rectangular, equally shaped matrices required |
| `nonbinary_transition`, `noninteger_cost` | Transition values must be0/1; point values must be integers |
| `malformed_row`, `missing_cost_matrix`, `missing_file` | Syntax, incomplete-input, and filesystem errors |
| `pdf_headings` | Literal PDF heading syntax should be accepted by the standalone loader |
| `heuristic_counterexample` | Frozen 4x4 counterexample: independent optimum14 versus original heuristic's15 |

`missing_file` intentionally names a file that does not exist; do not create it.
The small non-8x8 fixtures test the Part 2 API rather than the integrated
parser's separate 8x8 restriction.

## Do not confuse the two sample expectations

The API baseline expects **33** expansions because that is the original
implementation's actual count and is independently traced. The strict PDF CLI
template contains **9**, exactly as the PDF states. A 15-cell path cannot be
found in only nine expansions under the stated definition, so that mismatch
must remain visible rather than being hidden by changing the expected output.
