# Team10-ACI-GPS-Navigation-Agent-
A* search on an 8x8 grid (Vizag flood map). No diagonal moves; 0-cells are blockades. Print the path, path cost, space complexity (nodes expanded) and time complexity.

## Integrated Parts 1-4

- [single.ipynb](single.ipynb): modular implementation, detailed tests, and notebook execution.
- [single.py](single.py): equivalent self-contained Python submission.
- [EXPLANATION.md](EXPLANATION.md): design, correctness, usage, and PDF discrepancies.
- [inputPS10.txt](inputPS10.txt) / [outputPS10.txt](outputPS10.txt): sample input and generated report.
- [test_report.md](test_report.md): executed test results.

Run `python single.py` for navigation and `python single.py --test` for tests.
Run from this directory, or provide `--input` and `--output` paths.

The agreed objective minimises Part 2's converted cost:
`points[start] + sum(max_points - points[cell] for cell in path[1:])`.
The sample path and cost **38** match the PDF. Actual expansions are **36**
with the corrected admissible heuristic, versus **33** in original Part 2
and **9** in the PDF. Raw points (42 including start, 37 excluding it) are
separate from converted path cost.
See the explanation before claiming exact PDF sample compliance.
The older `Part2_AStar` directory is retained as historical, not imported code;
its original unscaled Manhattan heuristic can return suboptimal costs.

## Persistent tests for original Part 2

The [tests/](tests/README.md) folder contains detailed input fixtures, fixed
expected outputs, generated actual outputs, and a comparison report for the
original `Part2_AStar/ps10_part2_astar.py` (not the integrated solver).
Run `python tests/test_part2_astar.py`; mismatches produce a nonzero exit code.
See [tests/REPORT.md](tests/REPORT.md) for the executed results.

## Submission staging

[deliverables/](deliverables/SUBMISSION_CHECKLIST.md) contains the correctly
named G010 submission staging folder, a blank contribution workbook, a
four-page PDF/DOCX handwriting reference, and validation results for the
production-only submission export. All 34 tests pass on that export.
Complete the spreadsheet and supply the genuine handwritten scan before
creating the final ZIP; the staging folder is not yet submission-ready.
