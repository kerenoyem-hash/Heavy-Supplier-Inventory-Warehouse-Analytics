# Week 6 · Warehouse Operations, Capacity & Efficiency

**Project:** Heavy Supplier, Inventory & Warehouse Analytics (CadetX Virtual Work Experience)
**Sprint:** Fri 27 Nov – Thu 3 Dec 2026 · **Phase 2:** Product, Inventory & Warehouse Analytics
**Author:** Keren Oyem (Data Analyst) · **Tag:** `week-06`


## Goal

Benchmark the six warehouses on space, throughput, cost and service, and identify bottlenecks (catalogue tasks C1 to C7).

## What was delivered

| Task | Deliverable |
|---|---|
| C1 Space Utilisation | Floor area needed vs available, with stacking and usable-floor sensitivity; bin-zone usage |
| C2 Throughput | Monthly units in and out per branch, per employee and per sqft; peak months; seasonality |
| C3 Capacity | Storage capacity vs stock volume; years of outbound demand held in stock |
| C4 Product-Warehouse Alignment | Demand share vs stock share per product and branch; months of cover; rebalancing candidates |
| C5 Performance Scoring | Six-KPI branch scorecard with documented weights and sensitivity analysis |
| C6 Bottleneck Detection | Order-to-delivery, delivery-to-invoice and PO receiving delay by branch and year |
| C7 Utilisation Benchmarking | Each branch against the peer median |

## Main results

* **Space:** the stock needs 2,843% to 4,101% of each branch's floor area (3 m stacking, 60% usable floor). Stock at maximum levels would need only 7% to 18%.
* **Flow:** inflow is 18.0 times outflow.
* **Alignment:** stock is spread almost evenly (16.2% to 17.0% per branch) while demand ranges from 14.1% to 20.2%. Moving stock between branches is not actionable; the recommended action is to stop buying.
* **Scorecard:** Kolkata 97.6 · Ahmedabad 61.6 · Chennai 57.9 · Hyderabad 30.2 · Pune 18.3 · Delhi 1.2. Ahmedabad and Chennai are effectively tied for second.
* **Bottlenecks:** none at branch level. Order-to-delivery is 8.0 to 8.2 days everywhere; invoice date equals delivery date for all invoices.

## Files

| Path | Content |
|---|---|
| `notebooks/06_warehouse_ops.ipynb` | Analysis notebook (calls `src/warehouse.py`) |
| `src/warehouse.py` | All Week 6 calculations |
| `tests/test_warehouse.py` | Automated tests (22 passed) |
| `week-06/*.csv` | 20 output tables (space, throughput, alignment, scorecard, bottlenecks, data checks) |
| `week-06/sprint_notes_week06.md` | Sprint notes |
| `reports/phase2_summary.md` | Phase 2 summary (Weeks 4 to 6) |
| `docs/dq_issue_log_v3.csv` / `.xlsx` | Issue log, now including I29 to I31 |

## How to run

Run from the project folder (the one containing `data/processed/`).

1. Make sure the Week 2 Parquet layer exists. If not: `python -m src.cleaning`
2. Open `notebooks/06_warehouse_ops.ipynb` and run all cells. This writes the CSV files to `week-06/`.
3. Run the tests: `python -m pytest tests/test_warehouse.py -v`

**Requirements:** Python 3.13, pandas, numpy, matplotlib, duckdb, pytest.
**Inputs:** `data/processed/*.parquet` (Week 2) and `week-05/stock_health_status.csv` (ledger-based stock; if missing, stock is rebuilt as opening + IN − OUT).

## Assumptions

* Stacking height 3 m (tested at 2 to 4 m); usable floor 60% (tested at 50% to 70%).
* Reference date 31 Dec 2024; cancelled orders excluded; ADJUSTMENT movements excluded (direction unknown).
* Revenue comes from delivered orders (before GST), not from `branches.avg_monthly_revenue`.
* KPIs that vary by less than 5% between branches get zero weight in the scorecard.

## Issues logged this week

| ID | Issue |
|---|---|
| I29 | Ledger holds fewer units than the documents; 2,802 movements refer to cancelled orders |
| I30 | `branches.avg_monthly_revenue` is 5% to 11% of transaction revenue |
| I31 | Invoice date equals delivery date for every invoice |

## Known limitations

Floor area is estimated from volume with assumed stacking. Bin codes carry no aisle or level. Six branches make ranks indicative, not exact. Cost-to-revenue combines branch-table cost with transaction revenue (I30).

