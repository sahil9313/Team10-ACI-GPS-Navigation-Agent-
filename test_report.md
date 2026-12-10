# PS10 Part 4 - Test report

Status: **PASS**. Tests run: 34; failures: 0; errors: 0.

## Scope

- PDF input syntax, commented fixture syntax, BOM, signed points, file/CLI/prompt endpoints.
- Malformed rows/headings/files, types, matrix shapes, blocked/out-of-range endpoints.
- Four-directional movement, disconnected grids, identical endpoints, negative/zero points.
- Part 2's converted-cost objective, safe detours, rectangular/reversed routes, non-mutation.
- Zero-cost heuristic regression and a positive minimum entry-cost case.
- 120 seeded random grids compared with independent Bellman-Ford relaxation.
- Actual expansion instrumentation, exact deterministic output, real nonnegative timing.
- File/stdout equality, overwrite, I/O errors, CLI errors, alternate 8x8 evaluation input.

## PDF acceptance discrepancies (not claimed as passing)

The PDF sample path and converted cost **38** are reproduced exactly, using `start_points + sum(max_points - entered_cell_points)` as in Part 2. Raw points (42 including start, 37 excluding start) are a different measure. The corrected admissible heuristic yields **36** actual expansions on this sample (the original Part 2 code yields 33, not the PDF's 9). A 14-move path requires at least 14 expansions, so **9 cannot be its nodes-expanded count**. The tests verify actual points and independently count expansions; neither value is hard-coded into the solver. The points-to-cost transformation is the group's chosen convention; the PDF does not explicitly define it. The original unscaled Manhattan heuristic can return suboptimal costs on other inputs; the integrated implementation scales it by minimum entry cost, which is zero on this sample. Time is measured, not matched to the PDF's sample runtime. Seek instructor clarification before claiming exact PDF numeric compliance.

## Reproduce

Run `python single.py --test` from this directory, or run the notebook's test cell. Temporary test inputs/outputs are automatically removed. Submission input/output are untouched.

## Executed tests

```text
test_blocked_file_endpoint_rejected_without_output (__main__.NavigationTests.test_blocked_file_endpoint_rejected_without_output) ... ok
test_cli_invalid_coordinates_and_no_path_status (__main__.NavigationTests.test_cli_invalid_coordinates_and_no_path_status) ... ok
test_commented_fixture_and_inline_comments (__main__.NavigationTests.test_commented_fixture_and_inline_comments) ... ok
test_converted_cost_can_prefer_longer_safe_route (__main__.NavigationTests.test_converted_cost_can_prefer_longer_safe_route) ... ok
test_converted_cost_prefers_safe_cells (__main__.NavigationTests.test_converted_cost_prefers_safe_cells) ... ok
test_custom_neighbor_contract (__main__.NavigationTests.test_custom_neighbor_contract) ... ok
test_diagonal_only_connection_is_unreachable (__main__.NavigationTests.test_diagonal_only_connection_is_unreachable) ... ok
test_different_rectangular_grid_and_reversed_endpoints (__main__.NavigationTests.test_different_rectangular_grid_and_reversed_endpoints) ... ok
test_disconnected_grid_and_reachability (__main__.NavigationTests.test_disconnected_grid_and_reachability) ... ok
test_end_to_end_different_input_and_cli_overrides (__main__.NavigationTests.test_end_to_end_different_input_and_cli_overrides) ... ok
test_eof_during_prompt_is_explicit (__main__.NavigationTests.test_eof_during_prompt_is_explicit) ... ok
test_errors_leave_existing_output_untouched (__main__.NavigationTests.test_errors_leave_existing_output_untouched) ... ok
test_exact_report_text_and_file_stdout_equality (__main__.NavigationTests.test_exact_report_text_and_file_stdout_equality) ... ok
test_expansions_are_real_neighbor_enumerations (__main__.NavigationTests.test_expansions_are_real_neighbor_enumerations)
Instrument expansions independently, excluding the unexpanded goal. ... ok
test_file_endpoints_and_explicit_overrides (__main__.NavigationTests.test_file_endpoints_and_explicit_overrides) ... ok
test_invalid_api_matrices (__main__.NavigationTests.test_invalid_api_matrices) ... ok
test_invalid_coordinate_syntax (__main__.NavigationTests.test_invalid_coordinate_syntax) ... ok
test_invalid_endpoints (__main__.NavigationTests.test_invalid_endpoints) ... ok
test_invalid_file_encoding_is_reported (__main__.NavigationTests.test_invalid_file_encoding_is_reported) ... ok
test_malformed_files_rejected (__main__.NavigationTests.test_malformed_files_rejected) ... ok
test_negative_and_zero_rewards (__main__.NavigationTests.test_negative_and_zero_rewards) ... ok
test_neighbors_edges_corners_and_blockades (__main__.NavigationTests.test_neighbors_edges_corners_and_blockades) ... ok
test_no_path_report_and_file_overwrite (__main__.NavigationTests.test_no_path_report_and_file_overwrite) ... ok
test_non_integer_and_non_binary_file_values (__main__.NavigationTests.test_non_integer_and_non_binary_file_values) ... ok
test_one_missing_endpoint_prompts_once (__main__.NavigationTests.test_one_missing_endpoint_prompts_once) ... ok
test_output_write_error_is_reported (__main__.NavigationTests.test_output_write_error_is_reported) ... ok
test_pdf_headings_optional_endpoints_and_bom (__main__.NavigationTests.test_pdf_headings_optional_endpoints_and_bom) ... ok
test_pdf_sample_path_and_actual_points (__main__.NavigationTests.test_pdf_sample_path_and_actual_points)
Reproduce the PDF path and converted cost 38; raw points remain 42. ... ok
test_positive_minimum_entry_cost_when_maximum_is_blocked (__main__.NavigationTests.test_positive_minimum_entry_cost_when_maximum_is_blocked) ... ok
test_randomized_grids_against_independent_oracle (__main__.NavigationTests.test_randomized_grids_against_independent_oracle) ... ok
test_search_does_not_mutate_inputs (__main__.NavigationTests.test_search_does_not_mutate_inputs) ... ok
test_signed_costs_preserved (__main__.NavigationTests.test_signed_costs_preserved) ... ok
test_start_equals_goal (__main__.NavigationTests.test_start_equals_goal) ... ok
test_zero_cost_moves_do_not_allow_suboptimal_early_goal (__main__.NavigationTests.test_zero_cost_moves_do_not_allow_suboptimal_early_goal)
Unscaled Manhattan returns 15 here; the true converted optimum is 14. ... ok

----------------------------------------------------------------------
Ran 34 tests in 0.222s

OK
```
