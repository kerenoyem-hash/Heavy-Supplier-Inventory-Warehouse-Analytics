# Sprint 6 Notes: Warehouse Operations, Capacity & Efficiency

**Project:** Heavy Supplier, Inventory & Warehouse Analytics (CadetX Virtual Work Experience)
**Sprint:** Week 06 · Fri 27 Nov – Thu 3 Dec 2026 (Days 36–42)
**Prepared by:** Keren Oyem (Data Analyst, individual submission)
**Phase:** Phase 2 · Product, Inventory & Warehouse Analytics

> Items marked **[FILL IN]** need information only you have (commit hash and submission time).

---

## 1. Sprint goal

Benchmark the six warehouses on space, throughput, cost and service, and identify bottlenecks.

## 2. Selected tasks

| Code | Catalogue task | Covered by | Status |
|---|---|---|---|
| C1 | Space Utilisation | Notebook section C1 | Done |
| C2 | Throughput | Notebook section C2 | Done |
| C3 | Capacity | Notebook section C3 | Done |
| C4 | Product-Warehouse Alignment | Notebook section C4 | Done |
| C5 | Performance Scoring | Notebook section C5 | Done |
| C6 | Operational Bottleneck Detection | Notebook section C6 | Done |
| C7 | Utilisation Benchmarking | Notebook section C7 | Done |

Completion: **7 of 7 catalogue tasks closed**; cumulative **23 of 59 (39%)**.

### Deliverables

| Deliverable | Location |
|---|---|
| Warehouse operations notebook | `notebooks/06_warehouse_ops.ipynb` |
| Reusable module | `src/warehouse.py` |
| Automated tests | `tests/test_warehouse.py` (22 passed) |
| Throughput tables | `week-06/throughput_monthly.csv`, `throughput_summary.csv`, `peak_months.csv` |
| Space and capacity | `week-06/space_utilisation.csv`, `space_sensitivity.csv`, `zone_usage.csv`, `capacity_summary.csv` |
| Alignment and rebalancing | `week-06/alignment_matrix.csv`, `branch_alignment.csv`, `rebalancing_candidates.csv`, `core_alignment.csv` |
| Branch scorecard and benchmarking | `week-06/warehouse_scorecard.csv`, `scorecard_weights.csv`, `scorecard_sensitivity.csv`, `kpi_spread.csv`, `utilisation_benchmark.csv` |
| Bottlenecks | `week-06/bottlenecks.csv`, `bottlenecks_by_year.csv` |
| Data checks | `week-06/revenue_cost_check.csv`, `cancelled_ledger_movements.csv` |
| Phase 2 summary | `reports/phase2_summary.md` |

## 3. Work log

| Area | Work done |
|---|---|
| Set-up | Loaded the Week 2 Parquet layer and the Week 5 ledger-based stock; built `src/warehouse.py` so the notebook only calls functions |
| Space and capacity (C1, C3) | Stock volume against floor area with stacking and usable-floor sensitivity; bin-zone usage; capacity summary |
| Throughput (C2) | Monthly units in and out per branch, per employee and per sqft; peak months; seasonality |
| Alignment (C4) | Demand share against stock share per product and branch; months of cover; rebalancing candidates |
| Scoring and benchmarking (C5, C7) | Revenue check against transactions; six-KPI scorecard; sensitivity (equal weights, leave-one-out, z-score, 10,000 random weightings); peer-median benchmark |
| Bottlenecks (C6) | Order-to-delivery, delivery-to-invoice and PO receiving delay by branch and year |
| Quality | 22 automated tests (unit and real-data checks); issues I29 to I31 added to the issue log |
| Reporting | Phase 2 summary and these sprint notes |

## 4. Review: what was delivered

### C1 and C3: Space and capacity
* Stock needs **2,843% to 4,101%** of each branch's floor area (3 m stacking, 60% usable floor). Even the most generous case (4 m, 70%) needs 1,828% to 2,637%.
* Stock at the maximum levels would need only 7% to 18% of the floor area, so the policy maxima fit; the actual stock does not.
* Storage capacity (about 5,000 to 7,600 m³ per branch) equals 2% to 4% of stock volume. Stock equals 84 to 127 years of outbound demand.
* Zones A to F are all in use. Kolkata Zone B holds the largest single share of a branch's volume (54%).

### C2: Throughput
* Inflow is **18.0 times** outflow across the branches (14.8 to 21.9 by branch). The warehouses mainly receive.
* Outbound units per employee per month: Kolkata 58.7 (49 employees) is highest; Delhi 25.2 (92 employees) is lowest.
* Peak months differ by branch. Across branches August is the busiest calendar month (index 1.10) and February the quietest (0.93), consistent with Week 4's July peak and February low.

### C4: Alignment
* Stock is spread almost evenly (**16.2% to 17.0%** per branch) while demand ranges **14.1% to 20.2%**. The correlation between demand share and stock share is **-0.31**: stock does not follow demand.
* Largest mismatch: Chennai has 20.2% of demand but 16.8% of stock (-3.5 points). Hyderabad has 14.1% of demand but 16.8% of stock.
* 93% of product-branch pairs are within 5 points of their demand share. All 180 pairs hold more than 24 months of cover (shortest 63 years, median 97 years), so a stop-buy limit does not separate them.
* One rebalancing candidate (P004 Track Chain, Hyderabad to Chennai, INR 1.17 billion). It is **not actionable**: the receiver would still be above its maximum.

### C5 and C7: Scorecard and benchmarking
* Ranking: **1 Kolkata (97.6), 2 Ahmedabad (61.6), 3 Chennai (57.9), 4 Hyderabad (30.2), 5 Pune (18.3), 6 Delhi (1.2).**
* Order-to-delivery days and PO on-time rate barely differ between branches (variation under 5%), so they were given zero weight. This changed no ranks.
* Kolkata ranks first in 98% of 10,000 random weightings. Ahmedabad and Chennai swap places 2 and 3 under equal weights and when cost-to-revenue is dropped, so treat them as tied.
* Benchmark vs peer median (100): Kolkata earns 146 on revenue per sqft and 154 on outbound units per employee; Delhi 78 and 66.

### C6: Bottlenecks
* Order-to-delivery is 8.0 to 8.2 days at every branch, with the same 90th percentile (14 days). PO on-time rate is 85% everywhere.
* Invoice date equals delivery date for **100%** of invoices, so the delivery-to-invoice stage cannot show a bottleneck (issue I31).
* No branch-level bottleneck was found. This is reported as a finding.

## 5. Key results

| KPI | Result |
|---|---|
| Space needed vs available | 2,843% to 4,101% |
| Inflow vs outflow | 18.0 : 1 |
| Stock share per branch | 16.2% to 17.0% (demand 14.1% to 20.2%) |
| Scorecard leader / last | Kolkata (97.6) / Delhi (1.2) |
| Order-to-delivery range | 7.98 to 8.16 days |
| CSV outputs written | 20 |
| Pytest result | **22 passed** |

## 6. Decisions taken this sprint

1. **Ledger-based stock** from Week 5 (`stock_health_status.csv`); ADJUSTMENT movements excluded (direction unknown, I08).
2. **Reference date 31 Dec 2024**, as in Weeks 4 and 5; later ledger movements excluded.
3. **Cancelled orders excluded** from every measure, including 2,802 ledger movements that refer to cancelled orders (1.22% of inbound and 1.17% of outbound units).
4. **Revenue from transactions**, not `branches.avg_monthly_revenue` (it is 5% to 11% of actual, I30).
5. **Flat KPIs get zero weight** in the scorecard; the all-KPI version is kept for comparison.
6. **Space assumptions** (3 m stacking, 60% usable floor) are stated and tested at 2 to 4 m and 50% to 70%.
7. **Rebalancing is reported as not actionable**; the recommended action is to stop buying.

## 7. Retrospective (draft: edit to match the team discussion)

| Keep | Improve | Try |
|---|---|---|
| Logic in `src/warehouse.py`, notebook only calls it | Run every cell before saving and check that no cell is left without output | Neutralise flat KPIs from the start of a scorecard |
| Sensitivity checks on the scorecard | Check a field against transactions before using it (revenue failed) | Log data issues as soon as they appear |
| Takeaways printed by code from live numbers | Include the test result in the sprint notes | Ask the coordinator for the stacking height and usable floor share |

## 8. Risks and open questions

| Item | Impact | Next step |
|---|---|---|
| Stacking height and usable floor share are assumptions | Every space figure | Confirm with coordinator or Fields Documentation |
| Cost-to-revenue divides the branch-table cost by transaction revenue (two sources) | One scorecard KPI (20% nominal weight) | Resolve with I30; rank 2 and 3 are tied anyway |
| Invoice date equals delivery date for all invoices (I31) | Order-to-cash timing in Weeks 8 and 11 | Confirm what the invoice date represents |
| Ledger holds fewer units than the documents; cancelled-order movements in the ledger (I29) | Stock may be understated (about 1% from cancelled movements) | Investigate with the coordinator |
| Six branches only | Ranks are indicative | Use stable positions in reports, not exact scores |

## 9. Carry-over

None for the catalogue tasks. Issues **I29, I30 and I31** are logged in `docs/dq_issue_log_v3`. If the submission was after Thu 3 Dec 2026, 20:00 IST, record the date and reason here: **[FILL IN]**.

## 10. Definition of done

- [x] Scoring weights and normalisation documented and sensitivity-tested
- [x] All 7 catalogue tasks completed
- [x] Tests pass (22 passed)
- [x] Phase 2 summary written (`reports/phase2_summary.md`)
- [x] Issues I29 to I31 added to the issue log (`docs/dq_issue_log_v3`)
- [ ] Sprint notes, README week entry and git tag `week-06` pushed
- [ ] Repo link submitted in the portal

## 11. Submission

| Field | Value |
|---|---|
| Commit hash | [FILL IN] |
| Git tag | `week-06` |
| Portal submission time | [FILL IN] |
