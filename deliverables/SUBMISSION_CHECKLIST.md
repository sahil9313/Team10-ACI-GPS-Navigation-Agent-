# G010 PS10 deliverables - staging, not yet submission-ready

The names below follow PS10.pdf, pages 2-3. Group 10 is **G010**.
Topic: **GPSNavigationAgent** (spaces removed for the ZIP topic component).

## Required final folder and ZIP names

- Folder: `G010_A1_PS10_GPSNavigationAgent`
- ZIP: `G010_A1_PS10_GPSNavigationAgent.zip`

The staging folder is [G010_A1_PS10_GPSNavigationAgent/](G010_A1_PS10_GPSNavigationAgent/).
It currently contains four files; the handwritten design scan is still missing.
No incomplete ZIP has been created.

| Required item | Exact filename | State |
|---|---|---|
| Complete single-file implementation | `single.py` | Production-only export; 34/34 tests passed |
| Tested input | `inputPS10.txt` | Official matrices plus start/goal |
| Generated output | `outputPS10.txt` | Produced by the staged code, not copied/fabricated |
| Contribution spreadsheet | `G010_Contribution.xlsx` | Correct headers and five blank rows; MUST complete |
| Handwritten, scanned design, at most four pages | `designPS10_G010.pdf` | MUST handwrite and scan; not present in staging |

The PDF does not prescribe a more specific `.py` filename. `single.py` is
retained for consistency. It uses only Python's standard library.

## Handwriting reference and evidence - do not put these in the final ZIP

- [Four-page typed design reference](reference/designPS10_G010.pdf)
- [Editable design reference](reference/designPS10_G010.docx)
- [Packaged-code validation results](reference/validation_results.md)

The typed reference PDF has the intended final basename but lives under
`reference/` and is labelled TYPED HANDWRITING REFERENCE on every page. It
does NOT satisfy the requirement for a handwritten scanned document. Handwrite
the four sections legibly in at most four pages, review them, scan to one PDF,
and place the scan in the staging folder as `designPS10_G010.pdf`.
The editable reference's pagination may vary by Word settings; the PDF is
verified to be exactly four pages.

## Complete the contribution sheet

Fill all five member rows using verified registration numbers and names.
The exact required columns are:

1. Student Registration Number
2. Name
3. Percentage of contribution out of 100%

Blank cells were requested and intentionally left blank; they are not final
data. Per the PDF, enter 0 for no contribution and 100 for each member who
contributed fully. The percentages do not have to sum to 100. Do not invent
registration numbers or contributions.

## Results and unresolved PDF items

- 34/34 tests pass on the actual staged production functions.
- The suite includes 120 independently checked randomized cases.
- The official sample path and converted cost38 match.
- Actual expanded nodes:36, not the PDF's9. Original Part 2 reports33.
- A 14-move path needs at least14 expansions; obtain instructor clarification.
- The chosen cost conversion reproduces38 but is not explicitly defined in
  the PDF. Confirm that interpretation rather than claiming exact compliance.
- No debug/test helpers execute or appear in the navigation-only submission.
  The full test suite remains in the development source, outside the ZIP.

## Final review and ZIP creation

1. Complete all five spreadsheet rows.
2. Replace the missing design item with the genuine handwritten scan.
3. Check every scan page is readable and the total is no more than four.
4. Review the unresolved algorithm/sample issues in the assignment discussion.
5. From the staging folder, run `python single.py` once more. Check the five
   output lines and retain the generated `outputPS10.txt`.
6. Confirm only the five required files are in the staging folder.
7. From `deliverables`, create the ZIP using the command below. It checks all
   five filenames, but you must manually verify handwriting and sheet content.

```powershell
$folder = ".\G010_A1_PS10_GPSNavigationAgent"
$required = @("single.py", "inputPS10.txt", "outputPS10.txt",
              "G010_Contribution.xlsx", "designPS10_G010.pdf")
$missing = @($required | Where-Object { -not (Test-Path -LiteralPath (Join-Path $folder $_) -PathType Leaf) })
if ($missing.Count -gt 0) { throw ("Missing deliverables: " + ($missing -join ", ")) }
Compress-Archive -LiteralPath $folder -DestinationPath ".\G010_A1_PS10_GPSNavigationAgent.zip"
```

Only one group member should upload the reviewed ZIP to Taxila > Assignment.
The PDF states one submission, no resubmission. Deadline: **14 December 2026,
11:55 PM IST**. This staging task does not upload or submit anything.
