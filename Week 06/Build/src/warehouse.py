"""Week 6 warehouse operations, capacity and efficiency (tasks C1 to C7).

All business logic lives here; notebooks/06_warehouse_ops.ipynb only calls it.
Reads the Week 2 Parquet layer (data/processed) and, if present, the Week 5
ledger-based stock file. Raw data is never modified. Cancelled orders are
excluded from every measure.

Run from the project folder:   python -m src.warehouse
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Settings and documented assumptions
# --------------------------------------------------------------------------
PROCESSED_DIR = Path(os.environ.get("PROCESSED_DIR", "data/processed"))
WEEK5_STOCK_CSV = Path("week-05/stock_health_status.csv")
OUT_DIR = Path("week-06")

SQFT_TO_M2 = 0.092903
M2_TO_SQFT = 1 / SQFT_TO_M2
REFERENCE_DATE = pd.Timestamp("2024-12-31")   # plan: reference date for recency measures

BASE_STACK_M = 3.0                  # assumed usable stacking height (m)
STACK_SENSITIVITY = (2.0, 3.0, 4.0)
USABLE_FRACTION = 0.60              # share of floor area used for storage (rest: aisles, dock, office)
USABLE_SENSITIVITY = (0.5, 0.6, 0.7)

# Scorecard: KPI -> (weight, direction, label). direction +1 = higher is better.
SCORECARD = {
    "outbound_units_per_employee": (0.25, +1, "Outbound units per employee per month"),
    "revenue_per_sqft":            (0.20, +1, "Revenue per sqft per month (INR)"),
    "cost_to_revenue":             (0.20, -1, "Operating cost / revenue"),
    "order_to_delivery_days":      (0.15, -1, "Mean order-to-delivery days"),
    "po_on_time_rate":             (0.10, +1, "PO on-time receipt rate"),
    "customers_served":            (0.10, +1, "Distinct customers served"),
}
WEIGHTS = {k: v[0] for k, v in SCORECARD.items()}
DIRECTION = {k: v[1] for k, v in SCORECARD.items()}

NEEDED_TABLES = [
    "branches", "products", "inventory_master", "stock_ledger",
    "sales_orders_header", "sales_orders_lines", "invoices",
    "purchase_orders_header",
]
KEYS = ["product_id", "branch_id"]


# --------------------------------------------------------------------------
# Loading and cleaning
# --------------------------------------------------------------------------
def load_tables(processed_dir=PROCESSED_DIR) -> dict:
    """Read the needed Parquet tables into DataFrames."""
    import duckdb                      # imported here so the module also works on pre-loaded tables
    processed_dir = Path(processed_dir)
    con = duckdb.connect()
    tables = {}
    try:
        for name in NEEDED_TABLES:
            path = processed_dir / f"{name}.parquet"
            if not path.exists():
                raise FileNotFoundError(f"{path} not found. Run `python -m src.cleaning` first.")
            tables[name] = con.execute(f"SELECT * FROM read_parquet('{path.as_posix()}')").df()
    finally:
        con.close()
    for table, cols in {
        "stock_ledger": ["movement_date"],
        "sales_orders_header": ["order_date", "delivery_date"],
        "invoices": ["invoice_date"],
        "purchase_orders_header": ["order_date", "expected_delivery_date", "received_date"],
    }.items():
        for c in cols:
            tables[table][c] = pd.to_datetime(tables[table][c])
    return tables


def _month_start(series: pd.Series) -> pd.Series:
    return series.dt.to_period("M").dt.to_timestamp()


def cancelled_document_ids(t: dict) -> set:
    so = t["sales_orders_header"]
    po = t["purchase_orders_header"]
    return set(so.loc[so["is_cancelled"], "so_id"]) | set(po.loc[po["is_cancelled"], "po_id"])


def clean_ledger(t: dict, ref: pd.Timestamp = REFERENCE_DATE):
    """Ledger up to the reference date (as in Week 5), without movements that reference a
    cancelled SO/PO. Returns (ledger, rows_removed_for_cancelled_references)."""
    led = t["stock_ledger"].copy()
    led = led[led["movement_date"] <= ref].copy()
    mask = led["reference_id"].isin(cancelled_document_ids(t))
    removed = int(mask.sum())
    led = led.loc[~mask].copy()
    led["month"] = _month_start(led["movement_date"])
    return led, removed


def cancelled_ledger_summary(t: dict, ref: pd.Timestamp = REFERENCE_DATE) -> pd.DataFrame:
    """Ledger movements that reference a cancelled SO/PO, by movement type (up to the reference date)."""
    led = t["stock_ledger"]
    led = led[led["movement_date"] <= ref]
    led = led.assign(cancelled_ref=led["reference_id"].isin(cancelled_document_ids(t)))
    tot = led.groupby("movement_type").agg(total_rows=("movement_id", "size"), total_units=("quantity", "sum"))
    can = (led[led["cancelled_ref"]].groupby("movement_type")
           .agg(cancelled_rows=("movement_id", "size"), cancelled_units=("quantity", "sum")))
    out = tot.join(can).fillna(0).reset_index()
    out["cancelled_units_pct"] = out["cancelled_units"] / out["total_units"] * 100
    return out


def stock_positions(t: dict, ledger: pd.DataFrame, week5_csv=WEEK5_STOCK_CSV) -> pd.DataFrame:
    """Ledger-based stock per product-branch.

    Uses the Week 5 file when available so Week 6 matches Week 5 exactly.
    Otherwise rebuilds opening + IN - OUT (ADJUSTMENT excluded: direction unknown, issue I08).
    """
    if week5_csv is not None and Path(week5_csv).exists():
        df = pd.read_csv(week5_csv, usecols=KEYS + ["ledger_stock"])
        df["stock_source"] = "Week 5 stock_health_status.csv"
        return df
    g = (ledger.pivot_table(index=KEYS, columns="movement_type", values="quantity",
                            aggfunc="sum", fill_value=0)
               .reindex(columns=["IN", "OUT"], fill_value=0).reset_index())
    df = t["inventory_master"][KEYS + ["opening_stock"]].merge(g, on=KEYS, how="left")
    df[["IN", "OUT"]] = df[["IN", "OUT"]].fillna(0)
    df["ledger_stock"] = df["opening_stock"] + df["IN"] - df["OUT"]
    df["stock_source"] = "Rebuilt: opening + IN - OUT (adjustments excluded)"
    return df[KEYS + ["ledger_stock", "stock_source"]]


def _pairs(t: dict, stock: pd.DataFrame) -> pd.DataFrame:
    """One row per product-branch with stock, volume and cost attached."""
    prod = t["products"][["product_id", "product_name", "category", "volume_m3", "unit_cost"]]
    df = (t["inventory_master"]
          .merge(stock[KEYS + ["ledger_stock"]], on=KEYS, how="left")
          .merge(prod, on="product_id", how="left"))
    df["ledger_stock"] = df["ledger_stock"].fillna(0)
    df["stock_m3"] = df["ledger_stock"] * df["volume_m3"]
    df["max_stock_m3"] = df["max_stock"] * df["volume_m3"]
    df["stock_value"] = df["ledger_stock"] * df["unit_cost"]
    return df


# --------------------------------------------------------------------------
# C1 / C3: space utilisation and capacity
# --------------------------------------------------------------------------
def space_utilisation(t: dict, stock: pd.DataFrame, stack_m: float = BASE_STACK_M,
                      usable_fraction: float = USABLE_FRACTION) -> pd.DataFrame:
    """Floor area needed to hold the stock vs the warehouse's floor area.

    required area (m2) = stock volume (m3) / stack height (m) / usable floor fraction
    """
    pr = _pairs(t, stock)
    g = pr.groupby("branch_id").agg(
        pairs=("product_id", "size"),
        stock_units=("ledger_stock", "sum"),
        stock_m3=("stock_m3", "sum"),
        max_stock_units=("max_stock", "sum"),
        max_stock_m3=("max_stock_m3", "sum"),
        stock_value=("stock_value", "sum"),
    ).reset_index()
    b = t["branches"][["branch_id", "branch_name", "warehouse_capacity_sqft", "total_employees"]]
    df = b.merge(g, on="branch_id", how="left")
    df["capacity_m2"] = df["warehouse_capacity_sqft"] * SQFT_TO_M2
    df["storage_capacity_m3"] = df["capacity_m2"] * usable_fraction * stack_m
    df["required_area_m2"] = df["stock_m3"] / (stack_m * usable_fraction)
    df["required_sqft"] = df["required_area_m2"] * M2_TO_SQFT
    df["utilisation_pct"] = df["required_area_m2"] / df["capacity_m2"] * 100
    df["utilisation_at_max_pct"] = df["max_stock_m3"] / (stack_m * usable_fraction) / df["capacity_m2"] * 100
    df["overflow_x"] = df["utilisation_pct"] / 100
    df["headroom_m3"] = df["storage_capacity_m3"] - df["stock_m3"]
    df["stack_m"] = stack_m
    df["usable_fraction"] = usable_fraction
    return df


def space_sensitivity(t: dict, stock: pd.DataFrame) -> pd.DataFrame:
    """Utilisation per branch across stacking heights and usable-floor fractions."""
    rows = []
    for h in STACK_SENSITIVITY:
        for f in USABLE_SENSITIVITY:
            s = space_utilisation(t, stock, h, f)[["branch_id", "branch_name", "utilisation_pct"]]
            s["stack_m"], s["usable_fraction"] = h, f
            s["is_base"] = (h == BASE_STACK_M) and (f == USABLE_FRACTION)
            rows.append(s)
    return pd.concat(rows, ignore_index=True)


def zone_usage(t: dict, stock: pd.DataFrame) -> pd.DataFrame:
    """Stock volume by bin zone (first letter of warehouse_bin). Each bin = one product-branch slot."""
    pr = _pairs(t, stock)
    pr["zone"] = pr["warehouse_bin"].astype(str).str.strip().str[0].str.upper()
    g = pr.groupby(["branch_id", "zone"]).agg(
        slots=("product_id", "size"), distinct_bins=("warehouse_bin", "nunique"),
        stock_units=("ledger_stock", "sum"), stock_m3=("stock_m3", "sum")).reset_index()
    g["share_of_branch_volume_pct"] = g["stock_m3"] / g.groupby("branch_id")["stock_m3"].transform("sum") * 100
    return g.merge(t["branches"][["branch_id", "branch_name"]], on="branch_id", how="left")


# --------------------------------------------------------------------------
# C2: throughput
# --------------------------------------------------------------------------
def monthly_throughput(t: dict, ledger: pd.DataFrame) -> pd.DataFrame:
    """Monthly units in / out per branch, per employee and per sqft. ADJUSTMENT kept separate."""
    piv = (ledger.pivot_table(index=["branch_id", "month"], columns="movement_type",
                              values="quantity", aggfunc="sum", fill_value=0)
                 .reindex(columns=["IN", "OUT", "ADJUSTMENT"], fill_value=0))
    piv.columns = ["units_in", "units_out", "units_adjusted"]
    piv["movements"] = ledger.groupby(["branch_id", "month"]).size()
    m = piv.reset_index().merge(
        t["branches"][["branch_id", "branch_name", "warehouse_capacity_sqft", "total_employees"]],
        on="branch_id", how="left")
    m["units_throughput"] = m["units_in"] + m["units_out"]
    m["throughput_per_employee"] = m["units_throughput"] / m["total_employees"]
    m["throughput_per_sqft"] = m["units_throughput"] / m["warehouse_capacity_sqft"]
    m["outbound_per_employee"] = m["units_out"] / m["total_employees"]
    m["outbound_per_sqft"] = m["units_out"] / m["warehouse_capacity_sqft"]
    m["movements_per_employee"] = m["movements"] / m["total_employees"]
    return m


def throughput_summary(monthly: pd.DataFrame) -> pd.DataFrame:
    g = monthly.groupby(["branch_id", "branch_name"]).agg(
        months=("month", "nunique"),
        avg_units_in=("units_in", "mean"), avg_units_out=("units_out", "mean"),
        avg_throughput=("units_throughput", "mean"),
        total_in=("units_in", "sum"), total_out=("units_out", "sum"),
        avg_throughput_per_employee=("throughput_per_employee", "mean"),
        avg_throughput_per_sqft=("throughput_per_sqft", "mean"),
        avg_outbound_per_employee=("outbound_per_employee", "mean"),
        avg_outbound_per_sqft=("outbound_per_sqft", "mean"),
        avg_movements_per_employee=("movements_per_employee", "mean"),
    ).reset_index()
    g["in_out_ratio"] = g["total_in"] / g["total_out"]
    return g


def peak_months(monthly: pd.DataFrame, top_n: int = 3, metric: str = "units_out") -> pd.DataFrame:
    d = monthly.sort_values(["branch_id", metric], ascending=[True, False])
    d = d.groupby("branch_id").head(top_n).copy()
    d["peak_rank"] = d.groupby("branch_id").cumcount() + 1
    return d[["branch_id", "branch_name", "peak_rank", "month", metric]]


def seasonality_index(monthly: pd.DataFrame, metric: str = "units_out") -> pd.DataFrame:
    """Average of each calendar month relative to the branch's overall monthly average (1.0 = average)."""
    d = monthly.copy()
    d["calendar_month"] = d["month"].dt.month
    cal = d.groupby(["branch_id", "calendar_month"])[metric].mean().rename("avg").reset_index()
    cal["index"] = cal["avg"] / cal.groupby("branch_id")["avg"].transform("mean")
    return cal.pivot(index="calendar_month", columns="branch_id", values="index")


def capacity_summary(space: pd.DataFrame, tsum: pd.DataFrame) -> pd.DataFrame:
    """C3: capacity vs stock vs flow, in comparable terms."""
    d = space.merge(tsum[["branch_id", "avg_units_out", "avg_units_in"]], on="branch_id", how="left")
    d["years_of_outbound_in_stock"] = d["stock_units"] / (d["avg_units_out"] * 12)
    d["stock_m3_per_sqft"] = d["stock_m3"] / d["warehouse_capacity_sqft"]
    d["storage_capacity_m3_per_employee"] = d["storage_capacity_m3"] / d["total_employees"]
    return d[["branch_id", "branch_name", "warehouse_capacity_sqft", "total_employees",
              "storage_capacity_m3", "stock_m3", "headroom_m3", "overflow_x",
              "utilisation_at_max_pct", "stock_m3_per_sqft", "years_of_outbound_in_stock"]]


# --------------------------------------------------------------------------
# C4: product-warehouse alignment
# --------------------------------------------------------------------------
def demand_by_pair(t: dict, months: int = 12, ref: pd.Timestamp = REFERENCE_DATE) -> pd.DataFrame:
    """Units sold per product-branch (cancelled orders excluded): total history and trailing window."""
    h = t["sales_orders_header"]
    h = h.loc[~h["is_cancelled"], ["so_id", "branch_id", "order_date"]]
    d = t["sales_orders_lines"][["so_id", "product_id", "quantity", "line_total"]].merge(h, on="so_id")
    total = d.groupby(KEYS).agg(demand_units_total=("quantity", "sum"), demand_revenue_total=("line_total", "sum"))
    start = ref - pd.DateOffset(months=months)
    recent = d[(d["order_date"] > start) & (d["order_date"] <= ref)]
    rec = recent.groupby(KEYS).agg(demand_units_window=("quantity", "sum"), demand_revenue_window=("line_total", "sum"))
    out = total.join(rec, how="left").fillna(0).reset_index()
    out["window_months"] = months
    return out


def core_products(demand: pd.DataFrame, share: float = 0.80) -> list:
    """Smallest set of top-revenue products reaching `share` of revenue (Week 4: the 10 'AX' products)."""
    r = demand.groupby("product_id")["demand_revenue_total"].sum().sort_values(ascending=False)
    cum = r.cumsum() / r.sum()
    n = int((cum.shift(fill_value=0) < share).sum())
    return [str(x) for x in r.index[:n]]


def alignment_matrix(t: dict, stock: pd.DataFrame, demand: pd.DataFrame,
                     gap_threshold_pp: float = 5.0, stop_buy_cover_months: float = 24.0) -> pd.DataFrame:
    """Per product-branch: share of the product's demand vs share of its stock across branches."""
    pr = _pairs(t, stock)[KEYS + ["product_name", "category", "ledger_stock", "max_stock",
                                  "unit_cost", "stock_value"]]
    df = pr.merge(demand, on=KEYS, how="left")
    num = ["demand_units_total", "demand_units_window", "demand_revenue_total", "demand_revenue_window"]
    df[num] = df[num].fillna(0)
    df["monthly_demand"] = df["demand_units_window"] / df["window_months"].fillna(12)
    tot_d = df.groupby("product_id")["demand_units_window"].transform("sum")
    tot_s = df.groupby("product_id")["ledger_stock"].transform("sum")
    df["demand_share_pct"] = np.where(tot_d > 0, df["demand_units_window"] / tot_d * 100, 0.0)
    df["stock_share_pct"] = np.where(tot_s > 0, df["ledger_stock"] / tot_s * 100, 0.0)
    df["gap_pp"] = df["stock_share_pct"] - df["demand_share_pct"]
    df["months_of_cover"] = np.where(df["monthly_demand"] > 0,
                                     df["ledger_stock"] / df["monthly_demand"].replace(0, np.nan), np.nan)
    df["no_recent_demand"] = df["monthly_demand"] == 0
    df["alignment"] = np.select(
        [df["gap_pp"] > gap_threshold_pp, df["gap_pp"] < -gap_threshold_pp],
        ["Over-stocked vs demand", "Under-stocked vs demand"], default="Aligned")
    df["above_max_units"] = (df["ledger_stock"] - df["max_stock"]).clip(lower=0)
    df["stop_buy"] = df["no_recent_demand"] | (df["months_of_cover"] >= stop_buy_cover_months)
    df["cover_years"] = df["months_of_cover"] / 12
    df["is_core"] = df["product_id"].isin(core_products(demand))
    return df.merge(t["branches"][["branch_id", "branch_name"]], on="branch_id", how="left")


def branch_alignment(matrix: pd.DataFrame) -> pd.DataFrame:
    g = matrix.groupby(["branch_id", "branch_name"]).agg(
        demand_units=("demand_units_window", "sum"), stock_units=("ledger_stock", "sum"),
        stock_value=("stock_value", "sum"), stop_buy_pairs=("stop_buy", "sum")).reset_index()
    g["demand_share_pct"] = g["demand_units"] / g["demand_units"].sum() * 100
    g["stock_share_pct"] = g["stock_units"] / g["stock_units"].sum() * 100
    g["stock_value_share_pct"] = g["stock_value"] / g["stock_value"].sum() * 100
    g["gap_pp"] = g["stock_share_pct"] - g["demand_share_pct"]
    g["months_of_cover"] = g["stock_units"] / (g["demand_units"] / 12).replace(0, np.nan)
    return g


def core_branch_alignment(matrix: pd.DataFrame) -> pd.DataFrame:
    """Week 4 recommendation 5: for the core (top 80% revenue) products only, each branch's share of
    core revenue vs its share of core stock value."""
    c = matrix[matrix["is_core"]]
    g = c.groupby(["branch_id", "branch_name"]).agg(
        core_revenue=("demand_revenue_window", "sum"), core_stock_value=("stock_value", "sum"),
        core_stock_units=("ledger_stock", "sum"), core_demand_units=("demand_units_window", "sum")).reset_index()
    g["core_revenue_share_pct"] = g["core_revenue"] / g["core_revenue"].sum() * 100
    g["core_stock_value_share_pct"] = g["core_stock_value"] / g["core_stock_value"].sum() * 100
    g["gap_pp"] = g["core_stock_value_share_pct"] - g["core_revenue_share_pct"]
    return g


def alignment_findings(matrix: pd.DataFrame, branch: pd.DataFrame, gap_threshold_pp: float = 5.0) -> dict:
    """Headline numbers for the alignment story."""
    return {
        "pairs": len(matrix),
        "pairs_aligned_pct": float((matrix["gap_pp"].abs() <= gap_threshold_pp).mean() * 100),
        "stock_share_min": float(branch["stock_share_pct"].min()),
        "stock_share_max": float(branch["stock_share_pct"].max()),
        "demand_share_min": float(branch["demand_share_pct"].min()),
        "demand_share_max": float(branch["demand_share_pct"].max()),
        "branch_corr": float(branch["stock_share_pct"].corr(branch["demand_share_pct"])),
        "median_cover_months": float(matrix["months_of_cover"].median()),
        "min_cover_months": float(matrix["months_of_cover"].min()),
        "min_cover_years": float(matrix["months_of_cover"].min() / 12),
    }


def rebalancing_candidates(matrix: pd.DataFrame, min_cover_ratio: float = 2.0) -> pd.DataFrame:
    """Per product: move stock from the highest-cover branch to the lowest-cover branch so both end
    with the same months of cover. Candidates only; every pair is above max, so stop-buy matters more."""
    rows = []
    for pid, g in matrix[matrix["monthly_demand"] > 0].groupby("product_id"):
        if len(g) < 2:
            continue
        donor = g.loc[g["months_of_cover"].idxmax()]
        recv = g.loc[g["months_of_cover"].idxmin()]
        if donor["branch_id"] == recv["branch_id"]:
            continue
        ratio = donor["months_of_cover"] / recv["months_of_cover"]
        if ratio < min_cover_ratio:
            continue
        x = (donor["ledger_stock"] * recv["monthly_demand"]
             - recv["ledger_stock"] * donor["monthly_demand"]) / (donor["monthly_demand"] + recv["monthly_demand"])
        x = int(np.floor(x))
        if x <= 0:
            continue
        rows.append({
            "product_id": pid, "product_name": donor["product_name"],
            "from_branch": donor["branch_name"], "to_branch": recv["branch_name"],
            "from_cover_months": donor["months_of_cover"], "to_cover_months": recv["months_of_cover"],
            "cover_ratio": ratio, "transfer_units": x,
            "transfer_value": x * donor["unit_cost"],
            "receiver_above_max_after": bool(recv["ledger_stock"] + x > recv["max_stock"]),
            "actionable": not bool(recv["ledger_stock"] + x > recv["max_stock"]),
        })
    cols = ["product_id", "product_name", "from_branch", "to_branch", "from_cover_months",
            "to_cover_months", "cover_ratio", "transfer_units", "transfer_value",
            "receiver_above_max_after", "actionable"]
    out = pd.DataFrame(rows, columns=cols)
    return out.sort_values("transfer_value", ascending=False).reset_index(drop=True)


# --------------------------------------------------------------------------
# C6: bottlenecks (order -> delivery -> invoice, PO receiving)
# --------------------------------------------------------------------------
def _sales_stage_times(t: dict) -> pd.DataFrame:
    so = t["sales_orders_header"]
    so = so.loc[~so["is_cancelled"], ["so_id", "customer_id", "branch_id", "order_date", "delivery_date"]]
    inv = t["invoices"][["so_id", "invoice_date"]].drop_duplicates("so_id")   # so_id is unique per invoice
    m = so.merge(inv, on="so_id", how="left")
    m["order_to_delivery"] = (m["delivery_date"] - m["order_date"]).dt.days
    m["delivery_to_invoice"] = (m["invoice_date"] - m["delivery_date"]).dt.days
    m["order_to_invoice"] = (m["invoice_date"] - m["order_date"]).dt.days
    m["year"] = m["order_date"].dt.year
    return m


def _po_times(t: dict) -> pd.DataFrame:
    po = t["purchase_orders_header"]
    po = po.loc[~po["is_cancelled"] & po["received_date"].notna()].copy()
    po["receipt_delay_days"] = (po["received_date"] - po["expected_delivery_date"]).dt.days
    po["actual_lead_time_days"] = (po["received_date"] - po["order_date"]).dt.days
    po["late"] = po["receipt_delay_days"] > 0
    po["year"] = po["order_date"].dt.year
    return po


def invoice_lag_check(t: dict) -> dict:
    """How far apart are the delivery date and the invoice date?"""
    s = _sales_stage_times(t)
    s = s[s["invoice_date"].notna()]
    lag = s["delivery_to_invoice"]
    return {"invoices": int(len(s)), "same_day_pct": float((lag == 0).mean() * 100),
            "min_lag": int(lag.min()), "max_lag": int(lag.max())}


def bottleneck_summary(t: dict, by=("branch_id",)) -> pd.DataFrame:
    by = list(by)
    s, p = _sales_stage_times(t), _po_times(t)
    q90 = lambda x: x.quantile(0.9)
    sg = s.groupby(by).agg(
        delivered_orders=("so_id", "size"),
        order_to_delivery_mean=("order_to_delivery", "mean"),
        order_to_delivery_p90=("order_to_delivery", q90),
        delivery_to_invoice_mean=("delivery_to_invoice", "mean"),
        delivery_to_invoice_p90=("delivery_to_invoice", q90),
        order_to_invoice_mean=("order_to_invoice", "mean"),
        customers_served=("customer_id", "nunique")).reset_index()
    pg = p.groupby(by).agg(
        received_pos=("po_id", "size"),
        po_on_time_rate=("late", lambda x: 1 - x.mean()),
        po_delay_mean=("receipt_delay_days", "mean"),
        po_delay_p90=("receipt_delay_days", q90),
        po_lead_time_mean=("actual_lead_time_days", "mean")).reset_index()
    out = sg.merge(pg, on=by, how="outer")
    if by == ["branch_id"]:
        out = out.merge(t["branches"][["branch_id", "branch_name"]], on="branch_id", how="left")
        for c in ["order_to_delivery_mean", "delivery_to_invoice_mean", "po_delay_mean"]:
            out[c + "_worst_rank"] = out[c].rank(ascending=False, method="min")
        out["po_on_time_worst_rank"] = out["po_on_time_rate"].rank(ascending=True, method="min")
    return out


# --------------------------------------------------------------------------
# C5 / C7: KPIs, scorecard, sensitivity, benchmarking
# --------------------------------------------------------------------------
def _span_months(t: dict) -> int:
    so = t["sales_orders_header"].loc[lambda d: ~d["is_cancelled"], "order_date"]
    return (so.max().year - so.min().year) * 12 + so.max().month - so.min().month + 1


def revenue_by_branch(t: dict) -> pd.DataFrame:
    """Actual revenue (before GST) from delivered orders and its monthly average."""
    so = t["sales_orders_header"]
    so = so.loc[~so["is_cancelled"]]
    n = _span_months(t)
    g = so.groupby("branch_id")["total_order_value"].sum().rename("revenue_total").reset_index()
    g["actual_monthly_revenue"] = g["revenue_total"] / n
    g["months_in_span"] = n
    return g


def revenue_cost_check(t: dict) -> pd.DataFrame:
    """Branch table fields vs transactions (the customer value field failed this test in Week 2)."""
    b = t["branches"][["branch_id", "branch_name", "avg_monthly_revenue", "monthly_operational_cost"]]
    d = b.merge(revenue_by_branch(t), on="branch_id", how="left")
    d["stated_vs_actual_pct"] = d["avg_monthly_revenue"] / d["actual_monthly_revenue"] * 100
    d["cost_to_revenue_stated"] = d["monthly_operational_cost"] / d["avg_monthly_revenue"]
    d["cost_to_revenue_actual"] = d["monthly_operational_cost"] / d["actual_monthly_revenue"]
    return d


def branch_kpis(t: dict, monthly: pd.DataFrame, bottle: pd.DataFrame, revenue_source: str = "actual") -> pd.DataFrame:
    rev = revenue_cost_check(t)
    col = "actual_monthly_revenue" if revenue_source == "actual" else "avg_monthly_revenue"
    k = rev[["branch_id", "branch_name", col, "monthly_operational_cost"]].rename(columns={col: "monthly_revenue"})
    k = k.merge(t["branches"][["branch_id", "warehouse_capacity_sqft", "total_employees", "service_center_available"]],
                on="branch_id")
    out_mean = monthly.groupby("branch_id")["units_out"].mean().rename("avg_units_out")
    k = k.merge(out_mean.reset_index(), on="branch_id")
    k["outbound_units_per_employee"] = k["avg_units_out"] / k["total_employees"]
    k["revenue_per_sqft"] = k["monthly_revenue"] / k["warehouse_capacity_sqft"]
    k["cost_to_revenue"] = k["monthly_operational_cost"] / k["monthly_revenue"]
    k = k.merge(bottle[["branch_id", "order_to_delivery_mean", "po_on_time_rate", "customers_served"]],
                on="branch_id").rename(columns={"order_to_delivery_mean": "order_to_delivery_days"})
    return k


def minmax_normalise(kpis: pd.DataFrame, direction: dict = DIRECTION) -> pd.DataFrame:
    """0-1 scores across branches; direction -1 flips so 1 is always best. A flat KPI scores 0.5."""
    out = pd.DataFrame(index=kpis.index)
    for c, d in direction.items():
        x = kpis[c].astype(float)
        rng = x.max() - x.min()
        s = pd.Series(0.5, index=x.index) if rng == 0 else (x - x.min()) / rng
        out[c] = s if d > 0 else 1 - s
    return out


def zscore_normalise(kpis: pd.DataFrame, direction: dict = DIRECTION) -> pd.DataFrame:
    out = pd.DataFrame(index=kpis.index)
    for c, d in direction.items():
        x = kpis[c].astype(float)
        z = pd.Series(0.0, index=x.index) if x.std(ddof=0) == 0 else (x - x.mean()) / x.std(ddof=0)
        out[c] = z * d
    return out


FLAT_CV_THRESHOLD = 0.05    # a KPI varying by less than 5% (CV) across branches cannot separate them


def flat_kpis(kpis: pd.DataFrame, weights: dict = WEIGHTS, threshold: float = FLAT_CV_THRESHOLD) -> list:
    out = []
    for c in weights:
        x = kpis[c].astype(float)
        cv = x.std(ddof=0) / abs(x.mean()) if x.mean() else 0.0
        if cv < threshold:
            out.append(c)
    return out


def effective_weights(kpis: pd.DataFrame, weights: dict = WEIGHTS, threshold: float = FLAT_CV_THRESHOLD) -> dict:
    """Weights after giving flat KPIs zero weight and rescaling the rest to sum to 1."""
    flat = set(flat_kpis(kpis, weights, threshold))
    active = {c: w for c, w in weights.items() if c not in flat} or dict(weights)
    s = sum(active.values())
    return {c: w / s for c, w in active.items()}


def check_weights(weights: dict) -> None:
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise ValueError(f"Scorecard weights must sum to 1, got {sum(weights.values()):.4f}")


def weighted_score(norm: pd.DataFrame, weights: dict) -> pd.Series:
    check_weights(weights)
    return sum(norm[c] * w for c, w in weights.items()) * 100


def warehouse_scorecard(kpis: pd.DataFrame, weights: dict = WEIGHTS, neutralise_flat: bool = True) -> pd.DataFrame:
    """Score = weighted min-max KPIs. Flat KPIs get zero weight (the all-KPI version is kept alongside)."""
    norm = minmax_normalise(kpis)
    eff = effective_weights(kpis, weights) if neutralise_flat else dict(weights)
    d = kpis.copy()
    for c in norm:
        d[c + "_norm"] = norm[c]
    d["score"] = weighted_score(norm, eff)
    d["rank"] = d["score"].rank(ascending=False, method="min").astype(int)
    d["score_all_kpis"] = weighted_score(norm, weights)
    d["rank_all_kpis"] = d["score_all_kpis"].rank(ascending=False, method="min").astype(int)
    return d.sort_values("rank").reset_index(drop=True)


def scorecard_weights_table(kpis: pd.DataFrame | None = None, weights: dict = WEIGHTS) -> pd.DataFrame:
    eff = effective_weights(kpis, weights) if kpis is not None else dict(weights)
    return pd.DataFrame([{"kpi": k, "label": SCORECARD[k][2], "weight": w,
                          "effective_weight": eff.get(k, 0.0),
                          "direction": "higher is better" if DIRECTION[k] > 0 else "lower is better"}
                         for k, w in weights.items()])


def kpi_spread(kpis: pd.DataFrame) -> pd.DataFrame:
    """Does each KPI actually separate the branches? Min-max exaggerates tiny differences."""
    eff = effective_weights(kpis)
    rows = []
    for c in WEIGHTS:
        x = kpis[c].astype(float)
        cv = x.std(ddof=0) / x.mean() if x.mean() else np.nan
        rows.append({"kpi": c, "min": x.min(), "max": x.max(), "mean": x.mean(),
                     "range_pct_of_mean": (x.max() - x.min()) / x.mean() * 100 if x.mean() else np.nan,
                     "cv": cv, "weight": WEIGHTS[c], "effective_weight": eff.get(c, 0.0),
                     "discriminates": bool(cv >= FLAT_CV_THRESHOLD)})
    return pd.DataFrame(rows)


def _rank(score: pd.Series) -> pd.Series:
    return score.rank(ascending=False, method="min").astype(int)


def scorecard_sensitivity(kpis: pd.DataFrame, weights: dict = WEIGHTS,
                          n_sims: int = 10_000, seed: int = 42) -> pd.DataFrame:
    """Rank of each branch under: base (flat KPIs removed), all six KPIs, equal weights,
    leave-one-KPI-out, z-score scaling and random weight sets. Six branches make ranks fragile."""
    norm = minmax_normalise(kpis)
    eff = effective_weights(kpis, weights)
    active = list(eff)
    k = len(active)
    out = pd.DataFrame({"branch_id": kpis["branch_id"], "branch_name": kpis["branch_name"]})
    out["rank_base"] = _rank(weighted_score(norm, eff))
    out["rank_with_flat_kpis"] = _rank(weighted_score(norm, weights))
    out["rank_equal_weights"] = _rank(weighted_score(norm, {c: 1 / k for c in active}))
    for c in active:
        rest = {x: w for x, w in eff.items() if x != c}
        if rest:
            s = sum(rest.values())
            out[f"rank_without_{c}"] = _rank(weighted_score(norm, {x: w / s for x, w in rest.items()}))
    z = zscore_normalise(kpis)
    out["rank_zscore"] = _rank(sum(z[c] * w for c, w in eff.items()))
    rng = np.random.default_rng(seed)
    w = rng.dirichlet(np.ones(k), size=n_sims)                       # n_sims x k
    scores = norm[active].to_numpy() @ w.T                           # branches x n_sims
    ranks = (-scores).argsort(axis=0).argsort(axis=0) + 1
    out["random_mean_rank"] = ranks.mean(axis=1)
    out["random_best_rank"] = ranks.min(axis=1)
    out["random_worst_rank"] = ranks.max(axis=1)
    out["random_pct_rank1"] = (ranks == 1).mean(axis=1) * 100
    out["random_pct_top3"] = (ranks <= 3).mean(axis=1) * 100
    rank_cols = [c for c in out.columns if c.startswith("rank_")]
    out["rank_min_across_scenarios"] = out[rank_cols].min(axis=1)
    out["rank_max_across_scenarios"] = out[rank_cols].max(axis=1)
    return out.sort_values("rank_base").reset_index(drop=True)


def utilisation_benchmark(space: pd.DataFrame, tsum: pd.DataFrame, kpis: pd.DataFrame) -> pd.DataFrame:
    """C7: each branch vs the peer median (index 100 = median)."""
    d = (space[["branch_id", "branch_name", "utilisation_pct", "utilisation_at_max_pct"]]
         .merge(tsum[["branch_id", "avg_outbound_per_sqft", "avg_throughput_per_sqft"]], on="branch_id")
         .merge(kpis[["branch_id", "revenue_per_sqft", "outbound_units_per_employee", "cost_to_revenue",
                      "monthly_operational_cost", "warehouse_capacity_sqft"]], on="branch_id"))
    d["cost_per_sqft"] = d["monthly_operational_cost"] / d["warehouse_capacity_sqft"]
    metrics = ["utilisation_pct", "avg_outbound_per_sqft", "revenue_per_sqft",
               "outbound_units_per_employee", "cost_per_sqft"]
    for m in metrics:
        d[m + "_idx"] = d[m] / d[m].median() * 100
    return d.drop(columns=["monthly_operational_cost", "warehouse_capacity_sqft"])


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------
def run_all(processed_dir=PROCESSED_DIR, week5_csv=WEEK5_STOCK_CSV, out_dir=OUT_DIR,
            write: bool = True, tables: dict | None = None) -> dict:
    """Run every Week 6 calculation. Pass `tables` to skip reading Parquet (used by tests)."""
    t = tables if tables is not None else load_tables(processed_dir)
    ledger, removed = clean_ledger(t)
    stock = stock_positions(t, ledger, week5_csv)
    res = {"tables": t, "ledger": ledger, "stock": stock}

    res["space"] = space_utilisation(t, stock)
    res["space_sensitivity"] = space_sensitivity(t, stock)
    res["zones"] = zone_usage(t, stock)
    res["monthly"] = monthly_throughput(t, ledger)
    res["throughput_summary"] = throughput_summary(res["monthly"])
    res["peaks"] = peak_months(res["monthly"])
    res["seasonality"] = seasonality_index(res["monthly"])
    res["capacity"] = capacity_summary(res["space"], res["throughput_summary"])

    res["demand"] = demand_by_pair(t)
    res["alignment"] = alignment_matrix(t, stock, res["demand"])
    res["branch_alignment"] = branch_alignment(res["alignment"])
    res["core_list"] = core_products(res["demand"])
    res["core_alignment"] = core_branch_alignment(res["alignment"])
    res["findings"] = alignment_findings(res["alignment"], res["branch_alignment"])
    res["cancelled_ledger"] = cancelled_ledger_summary(t)
    res["rebalancing"] = rebalancing_candidates(res["alignment"])

    res["bottlenecks"] = bottleneck_summary(t, ("branch_id",))
    res["bottlenecks_by_year"] = bottleneck_summary(t, ("branch_id", "year"))
    res["invoice_lag"] = invoice_lag_check(t)

    res["revenue_check"] = revenue_cost_check(t)
    res["kpis"] = branch_kpis(t, res["monthly"], res["bottlenecks"])
    res["weights"] = scorecard_weights_table(res["kpis"])
    res["scorecard"] = warehouse_scorecard(res["kpis"])
    res["kpi_spread"] = kpi_spread(res["kpis"])
    res["sensitivity"] = scorecard_sensitivity(res["kpis"])
    res["benchmark"] = utilisation_benchmark(res["space"], res["throughput_summary"], res["kpis"])

    res["notes"] = {"stock_source": stock["stock_source"].iloc[0],
                    "ledger_rows_removed_cancelled": removed,
                    "stack_m": BASE_STACK_M, "usable_fraction": USABLE_FRACTION}
    if write:
        export_csvs(res, out_dir)
    return res


def export_csvs(res: dict, out_dir=OUT_DIR) -> list:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "space_utilisation.csv": res["space"],
        "space_sensitivity.csv": res["space_sensitivity"],
        "zone_usage.csv": res["zones"],
        "throughput_monthly.csv": res["monthly"],
        "throughput_summary.csv": res["throughput_summary"],
        "peak_months.csv": res["peaks"],
        "capacity_summary.csv": res["capacity"],
        "alignment_matrix.csv": res["alignment"],
        "branch_alignment.csv": res["branch_alignment"],
        "core_alignment.csv": res["core_alignment"],
        "cancelled_ledger_movements.csv": res["cancelled_ledger"],
        "rebalancing_candidates.csv": res["rebalancing"],
        "bottlenecks.csv": res["bottlenecks"],
        "bottlenecks_by_year.csv": res["bottlenecks_by_year"],
        "revenue_cost_check.csv": res["revenue_check"],
        "scorecard_weights.csv": res["weights"],
        "kpi_spread.csv": res["kpi_spread"],
        "warehouse_scorecard.csv": res["scorecard"],
        "scorecard_sensitivity.csv": res["sensitivity"],
        "utilisation_benchmark.csv": res["benchmark"],
    }
    for name, df in files.items():
        df.to_csv(out_dir / name, index=False, encoding="utf-8-sig")
    return list(files)


if __name__ == "__main__":
    print("Wrote:", ", ".join(export_csvs(run_all(write=False))))
