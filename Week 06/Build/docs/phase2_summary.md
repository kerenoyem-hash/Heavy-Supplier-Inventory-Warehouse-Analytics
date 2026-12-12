# Phase 2 Summary: Product, Inventory & Warehouse Analytics (Weeks 4 to 6)

**Project:** Heavy Supplier, Inventory & Warehouse Analytics (CadetX)
**Prepared by:** Keren Oyem, Data Analyst
**Period:** Weeks 4 to 6 (13 Nov – 3 Dec 2026) · **Reference date:** 31 December 2024
**Notebooks:** `04_product_performance.ipynb`, `05_inventory_health.ipynb`, `06_warehouse_ops.ipynb`

## 1. Purpose and data

Phase 2 asked three questions: which products matter, how healthy is the stock, and how well do the six warehouses use space and people. All figures come from the cleaned Week 2 data layer. Cancelled orders are excluded. Stock is rebuilt from the stock ledger (Week 5) and valued at product unit cost.

## 2. Key findings by week

**Week 4: products and demand**
* 10 of 30 products bring 81.5% of revenue (INR 22,959 M before GST, 2019 to 2024); the top 3 bring 44.3%. Volumes are almost equal across products, so revenue follows price.
* Demand is steady (CV 0.14 to 0.19 for every product) and slowly falling: yearly revenue is about 5.0% lower in 2024 than in 2019.

**Week 5: inventory health**
* All 180 product-branch pairs are above their maximum. Stock is 19,130,292 units worth INR 278.77 billion, about 330 times the combined maximum levels.
* Turnover is 0.01 times a year (about 89 years of stock); 82.72% of value is older than 365 days.
* The cause is purchase line size (160 units against 10.5 for sales), not the number of orders. Purchasing continued: INR 50.83 billion in the last 12 months on pairs already above maximum.

**Week 6: warehouse operations**
* **Space:** the stock would need 2,843% to 4,101% of each branch's floor area (3 m stacking, 60% usable). Stock at the maximum levels would need only 7% to 18%, so the maxima fit and the actual stock does not.
* **Throughput:** inflow is 18.0 times outflow. Outbound units per employee per month range from 25.2 (Delhi, 92 employees) to 58.7 (Kolkata, 49 employees).
* **Alignment:** stock is split almost evenly (16.2% to 17.0% per branch) while demand ranges from 14.1% to 20.2% (correlation -0.31). Chennai has 20.2% of demand but 16.8% of stock; Hyderabad has 14.1% of demand but 16.8% of stock. Moving stock between branches would not help, because every branch is far above its maximum.
* **Scorecard:** Kolkata 97.6, Ahmedabad 61.6, Chennai 57.9, Hyderabad 30.2, Pune 18.3, Delhi 1.2. Kolkata ranks first in 98% of random weightings; Ahmedabad and Chennai are effectively tied for second.
* **Bottlenecks:** none at branch level. Order-to-delivery is 8.0 to 8.2 days everywhere and PO on-time rate is 85% everywhere.

## 3. How the findings connect

The business buys far more than it sells, and spreads what it buys evenly across branches instead of by demand. The result is stock that cannot physically fit, does not turn and is mostly over a year old. Branches differ in how well they use people and space, but not in delivery speed. The fix starts with purchasing, not with warehouse layout or transfers.

## 4. Recommendations, expected impact and priority

| # | Recommendation | Expected impact | Priority |
|---|---|---|---|
| 1 | Freeze new purchase orders for every pair above maximum, starting with P015 and P014 (Week 5). | Avoids up to INR 50.83 billion a year of purchasing (last 12 months, before GST). | High |
| 2 | Set purchase quantities from demand and months of cover, not lines of about 160 units (Week 5). | Removes the main cause of the 18:1 imbalance (about 94% of the gap). | High |
| 3 | Manage stock by value on the 10 AX products (Week 4). | Releases the most capital per unit of excess removed. | High |
| 4 | When purchasing resumes, allocate stock to branches by demand share, not evenly (Week 6). | Aligns Chennai (20.2% of demand, 16.8% of stock) and Hyderabad (14.1% of demand, 16.8% of stock). | Medium |
| 5 | Do not transfer stock between branches now (Week 6). | Avoids moves that leave the receiver above its maximum (the one candidate, INR 1.17 billion, is not actionable). | Medium |
| 6 | Review stock older than 365 days for returns, resale or write-down (Week 5). | Targets INR 230.60 billion of aged stock. | Medium |
| 7 | Investigate Delhi's productivity: 25.2 outbound units per employee against 58.7 at Kolkata (Week 6). | Identifies staffing or process gaps; scorecard rank 6 of 6. | Medium |
| 8 | Recalculate maximum levels (Week 10) and use them as the purchasing cap. | They total 57,916 units and would use only 7% to 18% of floor space, so they are feasible. | Medium |
| 9 | Review P015 supplier dependency in Week 7 (Week 4). | Lower concentration risk (21.2% of revenue). | Medium |
| 10 | Do not build delivery-speed rankings until invoice and delivery dates are confirmed (Week 6). | Avoids ranking branches on differences of 0.2 days. | Low |

## 5. Limitations and assumptions

* **Synthetic-looking data.** The figures are extreme (95 years of cover, stock needing 28 to 41 times the floor area), so results are for analysis practice, not real performance.
* **Space is estimated.** It uses volume with assumed stacking (3 m, tested at 2 to 4 m) and usable floor (60%, tested at 50% to 70%). Every branch is over capacity in all tested cases.
* **Ledger completeness (I29).** The ledger holds about 8.9% fewer units than the documents. 2,802 ledger movements refer to cancelled orders (1.22% of inbound and 1.17% of outbound units); they are excluded from Week 6 throughput but included in Week 5 stock.
* **Branch revenue field (I30).** `avg_monthly_revenue` is 5% to 11% of transaction revenue, so the scorecard uses transactions. Cost-to-revenue therefore divides the branch-table cost by transaction revenue (two sources), and its ranking effect is limited (dropping it swaps only ranks 2 and 3).
* **Invoice dates (I31).** Invoice date equals delivery date for 100% of invoices, so the delivery-to-invoice stage cannot be assessed.
* **Six branches.** Ranks are indicative. Order-to-delivery and PO on-time rate were given zero weight because they differ by less than 5% between branches.
* **ADJUSTMENT movements** (66,990 units) are excluded because their direction is unknown (I08).

## 6. Phase 2 checkpoint and hand-off to Phase 3

* Phase 2 deliverables are complete: product, inventory and warehouse analytics, with sensitivity-tested scoring (Week 6).
* **Week 7 (suppliers):** P015 dependency; supplier reliability against the 85% PO on-time rate.
* **Week 8 (customers):** use the invoice-date caveat (I31) when measuring days to pay.
* **Week 10:** recalculate safety stock, reorder points and maximum levels; the maxima are the feasible cap.
* **Week 11:** add scorecard KPIs to the Power BI model; add stock-to-max and months-of-cover alerts.
* **Issue log:** I29, I30 and I31 are logged in `docs/dq_issue_log_v3`.

## 7. Links

* Week 4: `week-04/`, `reports/week04_product_insights`
* Week 5: `week-05/`, `reports/week05_inventory_insights`
* Week 6: `week-06/` (20 CSV files), `notebooks/06_warehouse_ops.ipynb`, `src/warehouse.py`, `tests/test_warehouse.py`
