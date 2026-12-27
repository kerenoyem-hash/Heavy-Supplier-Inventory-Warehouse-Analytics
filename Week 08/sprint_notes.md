# Sprint 8 Notes

**Sprint / dates / Scrum Master:** Week 8, Fri 11 Dec to Thu 17 Dec 2026, Scrum Master Keren Oyem
**Notebook and documents completed:** 27 December 2026

**Team:** Individual project. Keren Oyem covers the Scrum Master, Data Analyst and Data Scientist roles.

## Sprint goal

Segment the 500 customers, estimate their value, and predict who is at risk of churning.

## Selected tasks

| Code | Description | Role | Estimate (h) | Status |
|---|---|---|---:|---|
| E1 | Purchase Behaviour (incl. payment behaviour) | DA | 8 | Complete |
| E2 | RFM | DA | 4 | Complete |
| E7 | Cohort | DA | 4 | Complete |
| E5 | Retention | DA | 3 | Complete |
| E3 | Segmentation & Personas | DS | 8 | Complete |
| E4 | CLV Estimation | DS | 8 | Complete |
| E6 | Churn | DS | 14 | Complete (null result documented) |
| E8 | High-Value Customers | DA | 4 | Complete |
| E9 | At-Risk Customers | DA | 4 | Complete |
| | Sprint documents, insight brief, submission | SM | 3 | Complete |

## Daily stand-ups

Full entries are in `week-08/standups.docx`. Summary (planned sprint days):

| Date | Done | Next | Blockers |
|---|---|---|---|
| Fri 11 Dec | Planning, pre-start checks, E1 | E2, E7, E5 | 180-day churn window gave only 5% to 6% churn; 90 days chosen after testing shorter windows |
| Sat 12 Dec | E2, E7, E5 | E3 | None |
| Sun 13 Dec | E3 | E4 | Weak cluster separation (silhouette 0.10); documented as a limitation |
| Mon 14 Dec | E4 | E6 | None |
| Tue 15 Dec | E6 | E8, E9 | Test ROC-AUC at chance; diagnostic cell added to explain it |
| Wed 16 Dec | E8, E9, fixes after review, review and retro | Notes, README, tag | Re-running the payment cell duplicated merged columns (KeyError), fixed with Restart and Run All; an IndentationError in the key-findings cell, fixed by replacing the cell |
| Thu 17 Dec | Notes, README, tag, submission | Week 9 | None |

## Review

**Delivered:** all nine tasks, the churn model and model card, and the insight brief.

**Key results**

- Revenue is evenly spread: top 20% of customers = 26.6% of revenue; 365 customers make 80%.
- Collections are the main risk: 41.8% of settled invoices paid late, 30% of invoices open and overdue, DSO 97 to 493 days (2019 to 2024).
- Three soft customer groups (silhouette 0.10); cluster 0 holds 42.4% of revenue.
- CLV is accurate in total (+2.1% against actual 2024 orders) but not for individuals; expected 12-month revenue INR 4,563 million.
- Churn cannot be predicted: test ROC-AUC 0.465 and 0.49 (0.5 = guessing); churn behaves like random order timing.
- Overdue watchlist: 65 customers, about INR 585 million of expected revenue.

**KPI changes:** no baseline exists for customer KPIs; this sprint creates them (RFM segments, CLV, payment behaviour, retention and churn measures).

**Links:** `notebooks/08_customer_analytics.ipynb`, `week-08/`, `week-08/charts/`, `models/churn_model_card.docx`, `reports/week08_customer_insights.docx`

## Retrospective

| Keep | Improve | Try |
|---|---|---|
| Test several churn windows against the data before choosing one | Check predictability before building models | Run the diagnostic checks before any churn work |
| Time-based split; threshold and model chosen on validation, not test | Run cells in order; Restart and Run All before saving | One setup cell that rebuilds derived tables so a re-run cannot duplicate columns |
| Report the null result with evidence and offer an alternative | Remove helper labels and placeholders before submission | Final output check listing every deliverable |

## Carry-over

None.

## Contribution tracker

| Member | Tasks | Commits |
|---|---|---|
| Keren Oyem | E1 to E9 (all) and all sprint documents | [FILL: number of commits] |

## Submission

| Item | Value |
|---|---|
| Commit hash | [FILL] |
| Tag | `week-08` |
| Portal submission time | [FILL] |
| Repository link | [FILL] |
