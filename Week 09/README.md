# Heavy Supplier, Inventory & Warehouse Analytics

CadetX Virtual Work Experience project by Keren Oyem, working solo.

## Overview
Analysis of 12 tables covering 6 branches, 30 products, 8 suppliers and 500 customers, to understand demand, inventory, suppliers and customers.

## Week 9: Demand and Inventory Level Forecasting
**Tasks:** F1 Product Demand Forecasting and F2 Inventory Level Forecasting (both complete).
**Sprint:** 18 to 24 December 2026. **Completed:** 29 December 2026 (late).

### Results
- Chosen models' WAPE on July to December 2024: **32.2%** (seasonal naive: 44.0%).
- Forecast demand, January to June 2025: **101,045 units**.
- All **180** product-branch pairs remain above maximum stock in June 2025.
- Median months of cover: **1,121**.

### How to run
1. Install: `pip install pandas numpy duckdb statsmodels lightgbm matplotlib`
2. Keep the cleaned Parquet files in `data/processed/` and `abc_xyz_classification.csv` in the project folder.
3. Create the input files: `python export_csv.py`
4. Run `python src/forecasting.py`, or run all cells in `notebooks/09_demand_forecasting.ipynb`.

### Files
| File | Content |
|---|---|
| `notebooks/09_demand_forecasting.ipynb` | Analysis, charts and explanations |
| `src/forecasting.py` | Forecasting module |
| `export_csv.py` | Creates the three input CSV files |
| `week09_outputs/` | Evaluation, model selection, forecast, projection and results |
| `reports/phase3_summary.docx` | Phase 3 summary (Weeks 7 to 9) |
| `week-09/sprint_notes.md` | Sprint record |

### Limitations
- No new purchase receipts are assumed in the projection.
- Sales units (about 1.23M) and ledger outflows (about 1.12M) do not match.
- Extreme stock levels need confirmation from the business.
