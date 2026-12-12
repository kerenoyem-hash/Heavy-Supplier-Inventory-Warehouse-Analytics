"""Week 6 tests. Unit tests use tiny hand-built tables and always run;
integration tests use data/processed and skip if it is missing.

Run:  python -m pytest tests/test_warehouse.py -v
"""
import numpy as np
import pandas as pd
import pytest

from src import warehouse as wh


def mini_tables():
    branches = pd.DataFrame({
        "branch_id": ["B1", "B2"], "branch_name": ["One", "Two"],
        "warehouse_capacity_sqft": [1000, 2000], "total_employees": [10, 20],
        "service_center_available": [True, False],
        "avg_monthly_revenue": [1000, 2000], "monthly_operational_cost": [100, 200]})
    products = pd.DataFrame({"product_id": ["P1"], "product_name": ["Part"], "category": ["c"],
                             "volume_m3": [0.1], "unit_cost": [10]})
    im = pd.DataFrame({"product_id": ["P1", "P1"], "branch_id": ["B1", "B2"],
                       "opening_stock": [0, 0], "max_stock": [10, 10], "current_stock": [0, 0],
                       "warehouse_bin": ["A01", "B02"]})
    so = pd.DataFrame({"so_id": ["S1", "S2"], "customer_id": ["C1", "C2"], "branch_id": ["B1", "B1"],
                       "order_date": pd.to_datetime(["2024-06-01", "2024-06-02"]),
                       "delivery_date": pd.to_datetime(["2024-06-05", "2024-06-06"]),
                       "is_cancelled": [False, True], "total_order_value": [500, 700]})
    po = pd.DataFrame({"po_id": ["PO1", "PO2"], "branch_id": ["B1", "B1"],
                       "order_date": pd.to_datetime(["2024-01-01", "2024-01-01"]),
                       "expected_delivery_date": pd.to_datetime(["2024-01-31", "2024-01-31"]),
                       "received_date": pd.to_datetime(["2024-02-02", None]),
                       "is_cancelled": [False, True]})
    led = pd.DataFrame({
        "movement_id": ["M1", "M2", "M3", "M4"], "product_id": ["P1"] * 4, "branch_id": ["B1"] * 4,
        "movement_type": ["IN", "OUT", "OUT", "IN"],
        "movement_date": pd.to_datetime(["2024-06-01"] * 4), "quantity": [100, 10, 5, 50],
        "reference_id": ["PO1", "S1", "S2", "PO2"]})   # S2 and PO2 are cancelled
    return {"branches": branches, "products": products, "inventory_master": im,
            "sales_orders_header": so, "po": po, "purchase_orders_header": po, "stock_ledger": led}


def test_weights_sum_to_one():
    assert abs(sum(wh.WEIGHTS.values()) - 1.0) < 1e-9
    wh.check_weights(wh.WEIGHTS)


def test_bad_weights_rejected():
    with pytest.raises(ValueError):
        wh.check_weights({"a": 0.5, "b": 0.4})


def test_scorecard_kpis_have_direction_and_weight():
    assert set(wh.WEIGHTS) == set(wh.DIRECTION)


def test_space_calculation_hand_checked():
    # 1000 units x 0.1 m3 = 100 m3; stack 2 m, 50% usable -> 100 m2 needed.
    # Branch 1 floor = 1000 sqft x 0.092903 = 92.903 m2 -> 107.64% utilised.
    t = mini_tables()
    stock = pd.DataFrame({"product_id": ["P1", "P1"], "branch_id": ["B1", "B2"],
                          "ledger_stock": [1000, 0]})
    s = wh.space_utilisation(t, stock, stack_m=2.0, usable_fraction=0.5).set_index("branch_id")
    assert s.loc["B1", "required_area_m2"] == pytest.approx(100.0)
    assert s.loc["B1", "utilisation_pct"] == pytest.approx(100.0 / (1000 * wh.SQFT_TO_M2) * 100)
    assert s.loc["B2", "utilisation_pct"] == 0


def test_higher_stack_lowers_utilisation():
    t = mini_tables()
    stock = pd.DataFrame({"product_id": ["P1"], "branch_id": ["B1"], "ledger_stock": [1000]})
    low = wh.space_utilisation(t, stock, 2.0).set_index("branch_id").loc["B1", "utilisation_pct"]
    high = wh.space_utilisation(t, stock, 4.0).set_index("branch_id").loc["B1", "utilisation_pct"]
    assert high == pytest.approx(low / 2)


def test_cancelled_movements_removed_from_ledger():
    t = mini_tables()
    led, removed = wh.clean_ledger(t)
    assert removed == 2
    assert set(led["reference_id"]) == {"PO1", "S1"}


def test_monthly_throughput_excludes_cancelled_and_keeps_adjustment_separate():
    t = mini_tables()
    led, _ = wh.clean_ledger(t)
    m = wh.monthly_throughput(t, led)
    row = m.iloc[0]
    assert row["units_in"] == 100 and row["units_out"] == 10
    assert row["units_adjusted"] == 0
    assert row["throughput_per_employee"] == pytest.approx(110 / 10)


def test_rebuilt_stock_is_opening_plus_in_minus_out():
    t = mini_tables()
    led, _ = wh.clean_ledger(t)
    st = wh.stock_positions(t, led, week5_csv=None).set_index("branch_id")
    assert st.loc["B1", "ledger_stock"] == 100 - 10


def test_minmax_normalise_direction_and_range():
    k = pd.DataFrame({c: [1.0, 2.0, 3.0] for c in wh.WEIGHTS})
    n = wh.minmax_normalise(k)
    assert n["revenue_per_sqft"].tolist() == [0.0, 0.5, 1.0]
    assert n["cost_to_revenue"].tolist() == [1.0, 0.5, 0.0]      # lower is better
    assert wh.minmax_normalise(pd.DataFrame({c: [5.0, 5.0] for c in wh.WEIGHTS})).eq(0.5).all().all()


def test_scorecard_ranks_are_complete_and_scores_bounded():
    rng = np.random.default_rng(0)
    k = pd.DataFrame({c: rng.random(6) for c in wh.WEIGHTS})
    k["branch_id"] = list("ABCDEF"); k["branch_name"] = list("ABCDEF")
    sc = wh.warehouse_scorecard(k)
    assert sorted(sc["rank"]) == [1, 2, 3, 4, 5, 6]
    assert sc["score"].between(0, 100).all()
    sens = wh.scorecard_sensitivity(k, n_sims=500)
    assert sens["random_pct_rank1"].sum() == pytest.approx(100.0)
    assert (sens["rank_min_across_scenarios"] <= sens["rank_max_across_scenarios"]).all()


def test_flat_kpi_gets_zero_weight_and_rest_rescaled():
    k = pd.DataFrame({c: [1.0, 2.0, 3.0] for c in wh.WEIGHTS})
    k["order_to_delivery_days"] = [8.00, 8.05, 8.10]          # under 5% variation
    assert wh.flat_kpis(k) == ["order_to_delivery_days"]
    eff = wh.effective_weights(k)
    assert "order_to_delivery_days" not in eff
    assert sum(eff.values()) == pytest.approx(1.0)
    assert eff["revenue_per_sqft"] == pytest.approx(wh.WEIGHTS["revenue_per_sqft"] / 0.85)


def test_core_products_reach_share_with_fewest_products():
    d = pd.DataFrame({"product_id": ["A", "B", "C", "D"], "demand_revenue_total": [50, 35, 10, 5]})
    assert wh.core_products(d, share=0.8) == ["A", "B"]          # 85% >= 80%; A alone is 50%


def test_ledger_stops_at_reference_date():
    t = mini_tables()
    t["stock_ledger"].loc[0, "movement_date"] = pd.Timestamp("2025-02-01")
    led, _ = wh.clean_ledger(t)
    assert (led["movement_date"] <= wh.REFERENCE_DATE).all()
    assert "M1" not in set(led["movement_id"])


def test_rebalancing_not_actionable_when_receiver_stays_above_max():
    m = pd.DataFrame({
        "product_id": ["P1", "P1"], "branch_id": ["B1", "B2"], "product_name": ["x", "x"],
        "ledger_stock": [1000, 100], "max_stock": [10, 10], "monthly_demand": [10.0, 10.0],
        "unit_cost": [5, 5], "branch_name": ["One", "Two"]})
    m["months_of_cover"] = m["ledger_stock"] / m["monthly_demand"]
    r = wh.rebalancing_candidates(m)
    assert len(r) == 1 and bool(r.loc[0, "receiver_above_max_after"]) and not bool(r.loc[0, "actionable"])


# ------------------------------------------------------------ integration
@pytest.fixture(scope="module")
def res(processed_dir):
    if not (processed_dir / "stock_ledger.parquet").exists():
        pytest.skip("data/processed not found")
    return wh.run_all(processed_dir=processed_dir, write=False)


def test_alignment_shares_sum_to_100_per_product(res):
    a = res["alignment"]
    for col in ["demand_share_pct", "stock_share_pct"]:
        s = a.groupby("product_id")[col].sum()
        s = s[s > 0]
        assert s.round(6).eq(100.0).all()


def test_branch_alignment_shares_sum_to_100(res):
    b = res["branch_alignment"]
    for col in ["demand_share_pct", "stock_share_pct", "stock_value_share_pct"]:
        assert b[col].sum() == pytest.approx(100.0)


def test_zone_shares_sum_to_100_per_branch(res):
    z = res["zones"].groupby("branch_id")["share_of_branch_volume_pct"].sum()
    assert z.round(6).eq(100.0).all()


def test_all_six_branches_scored_once(res):
    assert len(res["scorecard"]) == 6 and res["scorecard"]["branch_id"].is_unique


def test_no_cancelled_orders_in_throughput(res):
    t = res["tables"]
    cancelled = wh.cancelled_document_ids(t)
    assert not res["ledger"]["reference_id"].isin(cancelled).any()


def test_core_alignment_shares_sum_to_100(res):
    ca = res["core_alignment"]
    assert ca["core_revenue_share_pct"].sum() == pytest.approx(100.0)
    assert ca["core_stock_value_share_pct"].sum() == pytest.approx(100.0)
    assert len(res["core_list"]) >= 1


def test_effective_weights_sum_to_one(res):
    assert sum(wh.effective_weights(res["kpis"]).values()) == pytest.approx(1.0)


def test_stock_covers_every_inventory_pair(res):
    assert len(res["stock"]) == len(res["tables"]["inventory_master"])
