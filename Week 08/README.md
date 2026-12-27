# Heavy Supplier, Inventory & Warehouse Analytics

CadetX Virtual Work Experience · Data Analytics & Data Science

A unified analytics project for a heavy-machinery spare-parts business with six Indian branches. It uses historical warehouse, supplier, sales and finance data to analyse and optimise product movement, inventory levels, supplier performance and customer behaviour.

**Author:** Keren Oyem. Individual project covering the Scrum Master, Data Analyst and Data Scientist roles.

## Dataset

12 tables in `warehouse.duckdb` (about 605,000 rows, transactions January 2019 to January 2025): branches (6), products (30), inventory_master (180), suppliers (8), customers (500), sales_orders_header (20,000), sales_orders_lines (130,402), invoices (18,033), payments (19,257), purchase_orders_header (24,000), purchase_orders_lines (155,495), stock_ledger (237,230). Currency is INR; GST rates are 18% and 28%.

## Repository structure

```
data/raw/            Original CSVs (read-only)
data/processed/      Cleaned Parquet layer (Week 2)
sql/                 Star-schema DDL and KPI queries
src/                 cleaning.py, features.py, forecasting.py, optimisation.py
notebooks/           01_data_profiling ... 11_anomaly_risk (numbered by week)
models/              Saved models and model cards
dashboards/          Power BI file, PDF and PNG exports
reports/             Weekly insight briefs, phase summaries, final report
docs/                ERD, data dictionary, KPI framework, data-quality log, risk register
week-01 ... week-12/ One folder per sprint (sprint documents and outputs)
tests/               Data-quality and pipeline tests
```

## Setup

```bash
pip install duckdb pandas numpy scipy scikit-learn matplotlib seaborn lifetimes shap lightgbm joblib pytest pyarrow
```

Python 3.13 was used. `lifetimes` and `shap` can lag behind new Python versions; the Week 8 notebook falls back gracefully if either fails to run.

## How to run

```bash
python -m src.cleaning        # raw database -> data/processed/*.parquet
python -m pytest tests -q     # data-quality checks (rules, known issues, Parquet layer)
jupyter lab                   # then open the notebooks in order
```

Run Jupyter from the folder that contains `warehouse.duckdb` and `data/processed/`.

## Weekly log

| Week | Focus | Status | Key outputs |
|---|---|---|---|
| 1 | Set-up, data profiling, data model | Done | `notebooks/01_data_profiling.ipynb`, issue log v1 |
| 2 | Cleaning, validation, integrity checks | Done | `src/cleaning.py`, `tests/`, `data/processed/`, issue log v2 (28 issues) |
| 3 | Integration, features, baseline KPIs | [add entry] | |
| 4 | Product performance and demand | [add entry] | |
| 5 | Inventory health, turnover, ageing | [add entry] | |
| 6 | Warehouse operations and efficiency | [add entry] | |
| 7 | Supplier and procurement | [add entry] | |
| **8** | **Customer analytics, segmentation, churn** | **Done** | `notebooks/08_customer_analytics.ipynb`, `week-08/`, `models/churn_model.pkl`, model card, insight brief |
| 9 | Demand and inventory forecasting | [add entry] | |
| 10 | Inventory optimisation | [add entry] | |
| 11 | Anomaly detection and dashboards (part 1) | [add entry] | |
| 12 | Dashboards (part 2), KPI framework, strategy | [add entry] | |

## Week 8: customer analytics, segmentation and churn

**Goal:** segment the 500 customers, estimate their value, and predict who is at risk of churning.

**Notebook:** `notebooks/08_customer_analytics.ipynb` (tasks E1 to E9). Outputs are in `week-08/` and `week-08/charts/`; the model is in `models/`.

### Key results

| Area | Result |
|---|---|
| Scope | 500 customers, 18,033 non-cancelled orders, INR 29,254 million (incl. GST) |
| Revenue concentration | Top 20% of customers = 26.6% of revenue; 365 customers make 80%. Revenue is flat at about INR 4.9 billion a year |
| Payment behaviour | 41.8% of settled invoices paid late; collection rate about 80%; 30% of invoices open and overdue; DSO rose from 97 days (2019) to 493 days (2024); payment terms do not change behaviour |
| RFM and retention | Seven RFM segments; yearly retention 99.8%, quarterly 78.0% |
| Segments | k = 3, silhouette 0.10 (weak separation); cluster 0 = 42.4% of revenue |
| CLV | BG/NBD + Gamma-Gamma; hold-out total within 2.1% of actual orders; no individual-level skill; expected 12-month revenue INR 4,563 million |
| Churn | Defined as no order in the next 90 days. Test ROC-AUC 0.465 (logistic regression) and 0.49 (LightGBM), versus 0.457 for the naive rule: **no model beats chance** |
| Why | Order timing is random (gap CV 0.96); churn does not persist (correlation 0.05); churn is flat across recency groups; observed 25% vs 22% expected by chance |
| Recommendation | Use the overdue watchlist (65 customers, about INR 585 million of expected revenue) and collections follow-up instead of a churn model |

### Week 8 files

| File | Purpose |
|---|---|
| `week-08/rfm_segments.csv` | RFM scores and segments |
| `week-08/persona_cards.csv` | Persona cards for the three clusters |
| `week-08/clv_estimates.csv` | Model and historical CLV per customer |
| `week-08/cohort_retention_matrix.csv` | Cohort retention matrix |
| `week-08/high_value_customers.csv` | Top 20% by 12-month CLV |
| `week-08/at_risk_customers.csv`, `priority_retention_list.csv` | Model High band (indicative only) and top 25 by value at risk |
| `week-08/overdue_watchlist.csv` | Customers with no order for at least twice their usual gap |
| `week-08/customer_master_week08.csv`, `key_findings.json` | Combined customer table and key numbers |
| `models/churn_model.pkl`, `churn_metrics.csv`, `churn_model_info.json` | Churn model bundle and metrics |
| `models/churn_model_card.docx` | Model card |
| `reports/week08_customer_insights.docx` | Insight brief |

## Data-quality notes (from Week 2)

- `invoice_id` and `payment_id` values are re-issued on different records (197 and 202 surplus rows). Join invoices to orders on `so_id`; payments on `(payment_id, invoice_id)`.
- Use `payment_status_derived` instead of the stored `payment_status`, and `recalc_purchase_value_with_gst` instead of `customers.total_purchase_value`.
- Cancelled orders are excluded from revenue, spend, frequency and recency.
- Full issue log: `docs/dq_issue_log_v2.csv`.

## Conventions

- **Commit messages** are prefixed with member and area, for example `[DA-Keren] customer: add overdue watchlist`.
- **Tags:** one per sprint (`week-01` ... `week-12`).
- **Documents:** sprint records and reports are Word files (Times New Roman 12 pt, justified, 1.5 spacing); `README.md` and `sprint_notes.md` are the Markdown exceptions.
- **Reproducibility:** fixed random seed (42), dependencies pinned in `requirements.txt`.

## Licence and data

Programme dataset supplied by CadetX for the virtual work experience; for training use only.
