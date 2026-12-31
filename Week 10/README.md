# README

## Week 10: Inventory Optimisation – Safety Stock, Reorder Points and Stockout Risk
**Project:** Heavy Supplier, Inventory & Warehouse Analytics (CadetX)
**Sprint:** 25–31 December 2026
**Prepared by:** Keren Oyem

## Objective
Turn demand forecasts into recommended inventory policies for 180 product-branch pairs (30 products, 6 branches) and measure stockout and overstock risk.

## Tasks completed
| Code | Task |
|---|---|
| F3 | Stockout risk prediction |
| F4 | Reorder point optimisation |
| F5 | Safety stock calculation |
| F6 | Scenario-based inventory forecasting |

## Method
1. Mean daily demand from a 6-month gradient-boosting forecast (January–June 2025); variability from 2023–2024 sales.
2. Lead time mean and variability from received purchase orders.
3. Safety stock, reorder point, EOQ and maximum level per pair.
4. Monte Carlo simulation of current and recommended policies.
5. Scenarios: demand ±20%, lead time +25%, loss of the top supplier.

## Assumptions
- 95% cycle service level (project plan).
- Ordering cost INR 500 and holding rate 20% a year (placeholders).
- Unmet demand is lost; demand and lead time are independent.
- If the top supplier is lost, the other suppliers can absorb its orders.

## Key results (simulated)
| Measure | Current | Recommended |
|---|---|---|
| Cycle service level | 57.0% | 94.3% |
| Fill rate | 92.9% | 97.8% |
| Average stock value | INR 388m | INR 192m |

- Median reorder point rises from 62 to 112 units; median maximum falls from 310.5 to 150.
- Demand +20% or lead time +25% lowers service to about 89%.
- Actual stock (about INR 281,293m) is far above the recommended maximum.

## Files
| File | Description |
|---|---|
| `10_inventory_optimisation.ipynb` | Full analysis and explanations |
| `demand_forecast_6m.csv` | Forecast used as input |
| `recommended_policy.csv` | Recommended safety stock, reorder point, EOQ and max |
| `stockout_risk.csv` | Stockout risk, current vs recommended |
| `scenario_results.csv` | Scenario results |
| `sprint_notes.md` | Sprint plan, progress, review and retrospective |

## How to run
1. Place the notebook and `demand_forecast_6m.csv` in the project folder containing `data/processed/`.
2. Install dependencies: `pip install pandas numpy matplotlib pyarrow`
3. Open the notebook and choose **Restart & Run All**.

## Limitations
Costs are placeholders, the simulation reuses the history behind the policy, and stock values are not realised savings.
