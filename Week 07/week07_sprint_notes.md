# Week 7 Sprint Notes

**Sprint record: plan, stand-ups, burndown, review, retrospective and submission**
Heavy Supplier, Inventory & Warehouse Analytics · CadetX Virtual Work Experience

> This record follows the Appendix A sprint-notes template and also holds the sprint plan, stand-ups, burndown, review and retrospective.

---

## 1. Sprint details

| Item | Detail |
|---|---|
| Sprint | Week 7 (Phase 3: Supplier, Customer & Predictive Analytics) |
| Planned dates | Fri 4 Dec to Thu 10 Dec 2026 (Days 43 to 49) |
| Actual work | 15 Dec to 21 Dec 2026 (after the planned window) |
| Scrum Master | Keren Oyem (worked alone this sprint) |
| Team | Keren Oyem (DA) carried out all the work. Thomars (DS) and Timothy (DA): no contribution recorded this sprint |
| Sprint goal | Measure supplier contribution, reliability and concentration risk, and identify critical suppliers. |

## 2. Sprint plan: selected tasks

| Code | Task | Role | Owner | Status |
|---|---|---|---|---|
| D1 | Supplier Contribution | DA | Keren Oyem | Complete |
| D2 | Supplier Reliability | DA | Keren Oyem | Complete |
| D3 | Supplier Performance Comparison | DA | Keren Oyem | Complete |
| D4 | Dependency Risk | DS/DA | Keren Oyem | Complete |
| D5 | Critical Supplier Identification | DS/DA | Keren Oyem | Complete |
| D6 | Supplier Diversification | DS/DA | Keren Oyem | Complete |

**Planned effort:** about 60 h (3 members x about 20 h). **Actual effort:** not recorded in hours. All six tasks, and all sprint planning, stand-ups, review and retrospective, were done by Keren Oyem alone.

**Risks identified:**

- The sprint started after its planned window, so Weeks 8 and 9 are under time pressure.
- Early checks showed the suppliers are almost identical on delivery, price and volume, so a conventional weighted scorecard would rank noise. The approach was changed to a speed-versus-duty comparison.
- Supplier capacity, minimum order quantities and quality data are not in the dataset, so diversification results rest on an assumption.

## 3. Daily stand-ups

| Date | Done | Next | Blockers |
|---|---|---|---|
| 15 Dec | Reviewed the Week 7 plan. Defined five checks to settle before building: on-time rule, lead-time definition, import duty treatment, price baseline and scorecard weights. Wrote the check code | Run the checks on the data | None |
| 19 Dec | Fixed the database connection error. Ran the checks: suppliers are statistically identical on delay, all supply every product (HHI 0.125), duty is not in PO cost. Decided to replace the min-max scorecard | Build the notebook for D1 to D6 | None |
| 20 Dec | Built and ran 07_supplier_analytics.ipynb (D1 to D6). Saved the scorecard and risk CSV files | Issue log, charts, results workbook | None |
| 21 Dec | Re-ran the corrected notebook. Added issues I32 to I35 to the issue log (v4). Saved charts and workbook. Passed the pre-submission file check. Wrote the insight brief, sprint notes and README entry | Git commit, tag week-07, portal submission | Sprint is behind the planned dates |

## 4. Burndown

| Date | Catalogue tasks remaining | Note |
|---|---|---|
| 15 Dec | 6 | Pre-analysis checks defined |
| 19 Dec | 6 | Checks run; scorecard design changed |
| 20 Dec | 0 | D1 to D6 built and run in one notebook |
| 21 Dec | 0 | Corrected notebook, exports and issue log v4 done; brief, notes and README written |

## 5. Sprint review

### 5.1 What was delivered

| Code | Task | Where delivered |
|---|---|---|
| D1 | Supplier Contribution | Notebook section 1: spend, volume, duty and landed cost by supplier, category and branch |
| D2 | Supplier Reliability | Notebook section 2: on-time, delay, lead time, cancellation, stated vs actual, price variance, with tests |
| D3 | Supplier Performance Comparison | Notebook section 3: speed-versus-duty comparison, efficient frontier, weight sweep |
| D4 | Dependency Risk | Notebook section 4: HHI by company, category, product and branch-product |
| D5 | Critical Supplier Identification | Notebook section 5: criticality exposure and status rules |
| D6 | Supplier Diversification | Notebook section 6: loss-of-supplier and volume-shift scenarios |

### 5.2 Key results

- Suppliers cannot be told apart on delivery or price (on-time 84.2% to 85.3%; delay p = 0.877).
- No concentration: HHI 0.125 for every product; no single-sourced product or branch-product pair.
- The stated reliability score does not predict on-time delivery (rho = -0.44, p = 0.27).
- Efficient suppliers on speed and duty: SUP0002, SUP0003 and SUP0008.
- A moderate volume shift saves about INR 30 cr a year in duty with almost no change in lead time.

### 5.3 KPI baseline values (supplier and procurement)

| KPI | Value |
|---|---|
| On-time delivery rate | 84.9% (suppliers 84.2% to 85.3%) |
| Average delay | About 0.5 day (0.49 to 0.55 by supplier) |
| P90 delay / maximum delay | 2 to 3 days / 7 days |
| Lead-time variability (CV) | 0.06 to 0.16 (higher for short-lead suppliers) |
| PO cancellation rate | 9.9% (9.4% to 10.3% by supplier) |
| Spend share per supplier | 12.1% to 12.9% |
| Supplier concentration (HHI) | 0.125 company-wide; 0.125 to 0.126 per product |
| Purchase price variance | Within 0.1 percentage point of peers; +6.1% on average vs product master |
| Landed-cost uplift (import duty) | 9.5% overall (5% to 15% by supplier); INR 2,956 cr over 6 years |

### 5.4 Definition of done

| Criterion | Status |
|---|---|
| Each of the 8 suppliers scored on the same documented criteria | Done (notebook section 3) |
| Stated vs actual performance gaps evidenced | Done (notebook section 2) |
| All 6 catalogue tasks marked complete | Done |
| Sprint notes, README week entry and git tag week-07 pushed; link submitted in the portal | Done at submission (tag week-07 and portal link) |

## 6. Retrospective

*Based on the work done in this sprint.*

| Keep | Improve | Try |
|---|---|---|
| Checking the data before designing the scorecard: the checks showed the suppliers were identical, so the min-max scorecard was replaced. | Start the sprint on the planned Friday. Week 7 finished about 11 days after its planned end. | Ask the coordinator for the Fields Documentation to explain reliability_score and product_category. |
| Joining tables in pandas with row-count checks after each join. | Check the issue log before numbering new issues. The next ID was assumed wrongly at first (I29 instead of I32). | Run a quick spread check (describe and a statistical test) on every metric before building a score. |
| Flagging problems in the issue log instead of deleting data. | The pull request has no peer review because the work was done alone. | Get a second reviewer on the pull request when possible; otherwise record why it was not reviewed. |

## 7. Carry-over

**No catalogue tasks are carried over.** Open items and variances:

- **Schedule variance:** the sprint ran from 15 to 21 December against a plan of 4 to 10 December.
- **Open business questions:** I32 (meaning of supplier product_category) and I33 (meaning of reliability_score) need the coordinator or the Fields Documentation.
- **Earlier open items** are unchanged: adjustment direction (I08), genuine current_stock differences (I11), overpayments (I17) and the Week 6 items (I29 to I31).

## 8. Contribution tracker

| Member | Tasks | Commits | Pull requests | Stand-ups |
|---|---|---|---|---|
| Keren Oyem (DA, sole contributor) | 6 (D1 to D6) | See git log (tag week-07) | See GitHub history | 4 entries (15, 19, 20, 21 Dec) |

Thomars and Timothy: no recorded contribution to the Week 7 tasks.

## 9. Submission

| Item | Detail |
|---|---|
| Commit hash | Shown by tag week-07 in the git log |
| Git tag | week-07 |
| Repository link | Submitted through the CadetX portal |
| Portal submission time | Recorded by the CadetX portal at submission |
| Peer review | None: the pull request was merged by its author (work done alone) |
