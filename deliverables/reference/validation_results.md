# G010 PS10 - staged submission validation

Packaged code: `../G010_A1_PS10_GPSNavigationAgent/single.py`

**34/34 tests passed**, including **120 seeded random Bellman-Ford comparisons**. The original NavigationTests definitions were executed in the packaged production module's globals; tests therefore exercised the staged implementation, not a separate copy of its functions. Test-only imports were injected only into the validation process, not written to the submission.

## Production export

The submission copy intentionally excludes the development test class, test-report generator, notebook test runner, test-only imports and `--test`/`--report` switches. AST equivalence verifies every other production function unchanged. The only change to main is removal of test-only CLI controls. The development source/notebook are unchanged. No sample matrix, test fixture, debug helper or third-party dependency is included in the submission code.

Development source SHA-256: `47e5f35b37b009085b25e8111aed4d33cb01cdb0518a9ce7b5d40fa243477ce6`

Submission source SHA-256: `16d27912f53af1c9530dce27db95bccb59145993a1caa2b7ad253ac4b907841e`

## Actual packaged CLI output

Exit status: 0. Stderr: empty. Stdout matches outputPS10.txt exactly.

```text
For a start position of (0, 0) and goal position of (7, 7)
Path found with A* algorithm: [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 4), (2, 5), (3, 5), (4, 5), (5, 5), (5, 6), (6, 6), (6, 7), (7, 7)]
Path cost: 38
Space complexity of A* algorithm: 36
Time complexity of A* algorithm: 0.0002497999957995489
```

The exact sample path and converted cost38 match the PDF. The measured expansion count36 does not match the PDF's9. A 14-move path requires at least14 expansions; this remains an instructor-clarification item, not an asserted passing PDF check. The points-to-cost transformation is the chosen group convention and is not explicitly defined in the PDF. Timing is measured afresh rather than copied.

## Reproducing development tests

From the repository root, run `python single.py --test`. The submission copy is navigation-only; run it from its staging folder with `python single.py`.

## Test execution against staged code

```text
test_blocked_file_endpoint_rejected_without_output (packaged_validation.NavigationTests.test_blocked_file_endpoint_rejected_without_output) ... ok
test_cli_invalid_coordinates_and_no_path_status (packaged_validation.NavigationTests.test_cli_invalid_coordinates_and_no_path_status) ... ok
test_commented_fixture_and_inline_comments (packaged_validation.NavigationTests.test_commented_fixture_and_inline_comments) ... ok
test_converted_cost_can_prefer_longer_safe_route (packaged_validation.NavigationTests.test_converted_cost_can_prefer_longer_safe_route) ... ok
test_converted_cost_prefers_safe_cells (packaged_validation.NavigationTests.test_converted_cost_prefers_safe_cells) ... ok
test_custom_neighbor_contract (packaged_validation.NavigationTests.test_custom_neighbor_contract) ... ok
test_diagonal_only_connection_is_unreachable (packaged_validation.NavigationTests.test_diagonal_only_connection_is_unreachable) ... ok
test_different_rectangular_grid_and_reversed_endpoints (packaged_validation.NavigationTests.test_different_rectangular_grid_and_reversed_endpoints) ... ok
test_disconnected_grid_and_reachability (packaged_validation.NavigationTests.test_disconnected_grid_and_reachability) ... ok
test_end_to_end_different_input_and_cli_overrides (packaged_validation.NavigationTests.test_end_to_end_different_input_and_cli_overrides) ... ok
test_eof_during_prompt_is_explicit (packaged_validation.NavigationTests.test_eof_during_prompt_is_explicit) ... ok
test_errors_leave_existing_output_untouched (packaged_validation.NavigationTests.test_errors_leave_existing_output_untouched) ... ok
test_exact_report_text_and_file_stdout_equality (packaged_validation.NavigationTests.test_exact_report_text_and_file_stdout_equality) ... ok
test_expansions_are_real_neighbor_enumerations (packaged_validation.NavigationTests.test_expansions_are_real_neighbor_enumerations)
Instrument expansions independently, excluding the unexpanded goal. ... ok
test_file_endpoints_and_explicit_overrides (packaged_validation.NavigationTests.test_file_endpoints_and_explicit_overrides) ... ok
test_invalid_api_matrices (packaged_validation.NavigationTests.test_invalid_api_matrices) ... ok
test_invalid_coordinate_syntax (packaged_validation.NavigationTests.test_invalid_coordinate_syntax) ... ok
test_invalid_endpoints (packaged_validation.NavigationTests.test_invalid_endpoints) ... ok
test_invalid_file_encoding_is_reported (packaged_validation.NavigationTests.test_invalid_file_encoding_is_reported) ... ok
test_malformed_files_rejected (packaged_validation.NavigationTests.test_malformed_files_rejected) ... ok
test_negative_and_zero_rewards (packaged_validation.NavigationTests.test_negative_and_zero_rewards) ... ok
test_neighbors_edges_corners_and_blockades (packaged_validation.NavigationTests.test_neighbors_edges_corners_and_blockades) ... ok
test_no_path_report_and_file_overwrite (packaged_validation.NavigationTests.test_no_path_report_and_file_overwrite) ... ok
test_non_integer_and_non_binary_file_values (packaged_validation.NavigationTests.test_non_integer_and_non_binary_file_values) ... ok
test_one_missing_endpoint_prompts_once (packaged_validation.NavigationTests.test_one_missing_endpoint_prompts_once) ... ok
test_output_write_error_is_reported (packaged_validation.NavigationTests.test_output_write_error_is_reported) ... ok
test_pdf_headings_optional_endpoints_and_bom (packaged_validation.NavigationTests.test_pdf_headings_optional_endpoints_and_bom) ... ok
test_pdf_sample_path_and_actual_points (packaged_validation.NavigationTests.test_pdf_sample_path_and_actual_points)
Reproduce the PDF path and converted cost 38; raw points remain 42. ... ok
test_positive_minimum_entry_cost_when_maximum_is_blocked (packaged_validation.NavigationTests.test_positive_minimum_entry_cost_when_maximum_is_blocked) ... ok
test_randomized_grids_against_independent_oracle (packaged_validation.NavigationTests.test_randomized_grids_against_independent_oracle) ... ok
test_search_does_not_mutate_inputs (packaged_validation.NavigationTests.test_search_does_not_mutate_inputs) ... ok
test_signed_costs_preserved (packaged_validation.NavigationTests.test_signed_costs_preserved) ... ok
test_start_equals_goal (packaged_validation.NavigationTests.test_start_equals_goal) ... ok
test_zero_cost_moves_do_not_allow_suboptimal_early_goal (packaged_validation.NavigationTests.test_zero_cost_moves_do_not_allow_suboptimal_early_goal)
Unscaled Manhattan returns 15 here; the true converted optimum is 14. ... ok

----------------------------------------------------------------------
Ran 34 tests in 0.605s

OK
```
