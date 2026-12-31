# Week 10 Sprint Notes

**Sprint:** Week 10 · Fri 25 Dec – Thu 31 Dec 2026
**Prepared by:** Keren Oyem (Data Analyst, also covering Data Scientist and Scrum Master tasks)

## Sprint plan
**Goal:** Turn forecasts into recommended inventory policies and quantify stockout and overstock risk under scenarios.

**Planned effort:** about 45 h in the plan (holiday week, set for a team).

| Code | Task | Status |
|---|---|---|
| F3 | Stockout risk prediction | Complete |
| F4 | Reorder point optimisation | Complete |
| F5 | Safety stock calculation | Complete |
| F6 | Scenario-based inventory forecasting | Complete |

**Risks:** holiday week; ordering and holding costs not supplied.

## Progress log
| Date | Done | Next | Blockers |
|---|---|---|---|
| 29 Dec | Reviewed Week 10 requirements and listed the data needed | Gather data files | None |
| 30 Dec | Prepared data and 6-month forecast; built and ran the notebook | Documentation and submission | Real cost figures unavailable, placeholders used |

**Burndown:** 4 catalogue tasks planned, 4 complete, 0 remaining (30 Dec).

## Sprint review
| Result (simulated) | Current | Recommended |
|---|---|---|
| Cycle service level | 57.0% | 94.3% |
| Fill rate | 92.9% | 97.8% |
| Average stock value | INR 388m | INR 192m |

- The recommended policy is just short of the 95% service target.
- Demand +20% or lead time +25% lowers service to about 89%.
- Actual stock (about INR 281,293m) is far above the recommended maximum.

**Limitations:** costs are placeholders; the simulation reuses the history behind the policy; stock values are simulated, not realised savings.

**Files:** `10_inventory_optimisation.ipynb`, `demand_forecast_6m.csv`, `recommended_policy.csv`, `stockout_risk.csv`, `scenario_results.csv`

## Retrospective
- **Keep:** testing inventory policies by simulation before recommending them.
- **Improve:** start earlier and confirm cost assumptions at the beginning of the sprint.
- **Try:** a higher safety factor to reach 95% service.

## Contribution
All Week 10 tasks were handled by Keren Oyem. Commit history is in the repository.

## Carry-over
No catalogue tasks. Open item: confirm ordering and holding costs.

## Submission
Tag: `week-10`
