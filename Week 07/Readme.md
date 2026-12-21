## Week 07: Supplier & Procurement Analytics

**Sprint:** Week 7 (planned Fri 4 Dec to Thu 10 Dec 2026) · **Phase 3:** Supplier, Customer & Predictive Analytics
**Author:** Keren Oyem (Data Analyst)
**Catalogue tasks:** D1 Supplier Contribution · D2 Supplier Reliability · D3 Supplier Performance Comparison · D4 Dependency Risk · D5 Critical Supplier Identification · D6 Supplier Diversification

### Goal
Measure supplier contribution, reliability and concentration risk, and identify critical suppliers.

### Main results
- Suppliers cannot be told apart on delivery or price: on-time 84.2% to 85.3% (delay p = 0.877), cancellation 9.4% to 10.3%, price within 0.1 percentage point of peers.
- No concentration: every supplier holds 12.1% to 12.9% of spend, HHI is 0.125 to 0.126 for every product, and no product or branch-product pair is single-sourced.
- The stated reliability score (3 to 5) does not predict real on-time delivery (rho = -0.44, p = 0.27).
- Suppliers differ only on lead time (10 to 28 days) and import duty (5% to 15%). Efficient suppliers: SUP0002, SUP0003, SUP0008.
- Import duty adds INR 2,956 cr (9.5%) to INR 31,203 cr of spend over 6 years.
- A moderate volume shift to the efficient suppliers saves about INR 30 cr a year in duty with almost no change in average lead time (HHI 0.177).

### Deliverables
| File | Location |
|---|---|
| Analysis notebook | `notebooks/07_supplier_analytics.ipynb` |
| Supplier scorecard | `week-07/supplier_scorecard.csv` |
| Supplier risk register | `week-07/supplier_risk.csv` |
| All result tables | `week-07/week07_results_tables.xlsx` |
| Charts | `week-07/charts/` (3 PNG files) |
| Insight brief | `reports/week07_supplier_insights.docx` |
| Issue log v4 (new issues I32 to I35) | `docs/dq_issue_log_v4.xlsx` |
| Sprint notes | `week-07/week07_sprint_notes.docx` |

### How to run
1. Open a terminal in the project folder (the one containing `warehouse.duckdb`) and start Jupyter.
2. Install the packages if needed: `pip install duckdb pandas numpy scipy matplotlib openpyxl`.
3. Open `07_supplier_analytics.ipynb` and choose Kernel, then Restart and Run All.
4. The notebook opens the database read-only, so the raw data is never changed. It writes its outputs to `week-07/` and `docs/`.

### Assumptions
- On-time means `received_date <= expected_delivery_date`; cancelled POs are excluded from delivery measures.
- Spend is before GST. Import duty is a flat percentage of goods value for all 8 suppliers and is not already in PO unit cost. Landed cost is `line_total x (1 + duty / 100)`.
- `reliability_score` is assumed to be on a 1 to 5 scale.
- Speed-versus-duty comparison uses stated lead time (actual is stated plus about 0.5 day for every supplier).

### Limitations
- The data are very uniform across suppliers (typical of synthetic data), so results are stated as "no measurable difference".
- Supplier capacity, minimum order quantities and quality data are not available, so the diversification scenarios assume suppliers can absorb extra volume.
- Purchase volume is about 18 times sales volume (Week 5), so the duty saving shrinks if procurement moves towards demand.

### Open issues
I32 (meaning of `suppliers.product_category`) and I33 (meaning of `reliability_score`) need the coordinator or the Fields Documentation. I34 and I35 are documented. See `docs/dq_issue_log_v4.xlsx`.

### Status
Analysis complete. Git tag: `week-07`.

