# Week 9 Sprint Notes

- **Sprint dates:** Friday 18 to Thursday 24 December 2026
- **Work recorded:** 27 to 29 December 2026 (after the deadline)
- **Team:** Keren Oyem, working solo (all roles)

## Sprint goal
Build, back-test and select demand forecasts for 180 product-branch series and project inventory levels.

## Tasks
| Code | Task | Status |
|---|---|---|
| F1 | Product Demand Forecasting | Complete |
| F2 | Inventory Level Forecasting | Complete |

## Daily log
| Date | Done | Next | Blockers |
|---|---|---|---|
| 27 Dec | Reviewed Week 9 activities and requirements | Prepare data and code | None |
| 28 Dec | Prepared input files and ran the forecasting | Check outputs and report | Import error in the notebook cell (resolved) |
| 29 Dec | Checked outputs, completed notebook and Phase 3 summary | Submit; start Week 10 | None |

## Burndown (catalogue tasks remaining)
| 27 Dec | 28 Dec | 29 Dec |
|---|---|---|
| 2 | 2 | 0 |

## Review
- Six models compared on four rolling 6-month windows.
- Chosen mix WAPE 32.2% against 44.0% for seasonal naive; no fallback fits.
- Forecast of 101,045 units for January to June 2025.
- All 180 pairs projected above maximum stock.

## Retrospective
- **Keep:** comparing every model with a simple baseline and checking output files.
- **Improve:** start within the sprint dates and write explanations while building.
- **Try:** start Week 10 immediately, reusing the forecasts.

## Contribution
All analysis and documentation submitted by Keren Oyem, with AI assistance for code and drafting.

## Carry-over
No catalogue tasks. Open item: the gap between sales units and ledger outflows.

## Submission
Repository tag: `week-09`
