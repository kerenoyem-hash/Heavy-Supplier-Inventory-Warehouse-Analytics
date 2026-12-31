import glob
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings("ignore")
KEYS = ["product_id", "branch_id"]
H = 6
OUT = Path("week09_outputs")


def load():
    d = pd.read_csv("monthly_demand.csv", parse_dates=["month"])
    inv = pd.read_csv("inventory_master.csv")
    wide = d.pivot_table(index=KEYS, columns="month", values="qty",
                         aggfunc="sum")
    months = pd.date_range("2019-01-01", "2024-12-01", freq="MS")
    pairs = pd.MultiIndex.from_frame(inv[KEYS])
    wide = wide.reindex(index=pairs, columns=months).fillna(0)
    assert wide.shape == (180, 72), wide.shape
    return wide, inv


def naive(train):
    return np.repeat(train.values[:, -1:], H, axis=1)


def seasonal_naive(train):
    return train.values[:, -12:-12 + H].astype(float)


def moving_average(train):
    return np.repeat(train.values[:, -6:].mean(axis=1)[:, None], H, axis=1)


def per_series(train, fit):
    preds, failed = [], 0
    for y in train.values.astype(float):
        try:
            f = np.asarray(fit(pd.Series(y, index=train.columns)))
            assert np.isfinite(f).all()
        except Exception:
            f, failed = y[-12:-12 + H], failed + 1
        preds.append(f)
    if failed:
        print(f"  {failed} series fell back to seasonal naive")
    return np.clip(np.array(preds), 0, None)


def ets(train):
    return per_series(train, lambda y: ExponentialSmoothing(
        y, trend="add", damped_trend=True, seasonal="add",
        seasonal_periods=12).fit().forecast(H))


def sarima(train):
    return per_series(train, lambda y: SARIMAX(
        y, order=(1, 0, 1), seasonal_order=(0, 1, 1, 12),
        trend="c").fit(disp=False).forecast(H))


def features(history, month, ids):
    f = ids.copy()
    for lag in (1, 2, 3, 6, 12):
        f[f"lag{lag}"] = history[:, -lag]
    f["mean3"] = history[:, -3:].mean(axis=1)
    f["mean12"] = history[:, -12:].mean(axis=1)
    f["month"] = month
    return f


def lightgbm(train):
    ids = train.index.to_frame(index=False).astype("category")
    values = train.values.astype(float)
    X, y = [], []
    for t in range(12, values.shape[1]):
        X.append(features(values[:, :t], train.columns[t].month, ids))
        y.append(values[:, t])
    model = LGBMRegressor(n_estimators=400, learning_rate=0.03,
                          num_leaves=31, random_state=42, verbose=-1)
    model.fit(pd.concat(X, ignore_index=True), np.concatenate(y))
    history = values
    future = pd.date_range(train.columns[-1], periods=H + 1, freq="MS")[1:]
    for m in future:
        p = np.clip(model.predict(features(history, m.month, ids)), 0, None)
        history = np.column_stack([history, p])
    return history[:, -H:]


MODELS = {"naive": naive, "seasonal_naive": seasonal_naive,
          "moving_average": moving_average, "ets": ets,
          "sarima": sarima, "lightgbm": lightgbm}


def score(df):
    err = df["forecast"] - df["actual"]
    return pd.Series({"WAPE": err.abs().sum() / df["actual"].sum(),
                      "MAE": err.abs().mean(),
                      "RMSE": np.sqrt((err ** 2).mean()),
                      "bias": err.sum() / df["actual"].sum()})


def scores(df, by):
    return pd.DataFrame([
        dict(zip(by, k), **score(g)) for k, g in df.groupby(by)])


def backtest(wide):
    rows = []
    # training months: to Dec-22, Jun-23, Dec-23, Jun-24
    for window, end in enumerate((48, 54, 60, 66), start=1):
        train, test = wide.iloc[:, :end], wide.iloc[:, end:end + H]
        for name, model in MODELS.items():
            print("window", window, name)
            pred = model(train)
            r = wide.index.to_frame(index=False).loc[
                np.repeat(np.arange(len(wide)), H)].reset_index(drop=True)
            r["month"] = np.tile(test.columns, len(wide))
            r["actual"] = test.values.ravel()
            r["forecast"] = pred.ravel()
            r["model"], r["window"] = name, window
            rows.append(r)
    return pd.concat(rows, ignore_index=True)


def main():
    OUT.mkdir(exist_ok=True)
    wide, inv = load()
    files = sorted(glob.glob("abc_xyz_classification*.csv"))
    assert files, "Put the ABC-XYZ CSV in this folder"
    classes = pd.read_csv(files[0])[KEYS + ["class"]]

    bt = backtest(wide).merge(classes, on=KEYS, how="left")
    assert bt["class"].notna().all(), "Some pairs have no ABC-XYZ class"

    # choose on windows 1-3, check on window 4 (Jul-Dec 2024)
    select = scores(bt[bt["window"] < 4], ["class", "model"])
    chosen = select.loc[select.groupby("class")["WAPE"].idxmin(),
                        ["class", "model"]]
    hold = bt[bt["window"] == 4]
    picked = hold.merge(chosen, on=["class", "model"])
    base = hold[hold["model"] == "seasonal_naive"]

    evaluation = pd.concat([
        scores(bt, ["model", "window"]),
        scores(hold, ["model"]).assign(window="holdout")])
    evaluation.to_csv(OUT / "forecast_evaluation.csv", index=False)
    chosen.to_csv(OUT / "model_selection.csv", index=False)

    future = pd.date_range("2025-01-01", periods=H, freq="MS")
    by_model = {}
    fc = []
    for i, (p, b) in enumerate(wide.index):
        cls = classes.set_index(KEYS).loc[(p, b), "class"]
        name = chosen.set_index("class").loc[cls, "model"]
        if name not in by_model:
            print("final forecast", name)
            by_model[name] = MODELS[name](wide)
        for m, q in zip(future, by_model[name][i]):
            fc.append([p, b, m, cls, name, q])
    fc = pd.DataFrame(fc, columns=KEYS + [
        "month", "class", "model", "forecast_qty"])
    fc.to_csv(OUT / "demand_forecast.csv", index=False)

    stock = pd.read_csv("stock_2024.csv")
    proj = fc.merge(stock, on=KEYS, how="left").merge(
        inv[KEYS + ["max_stock"]], on=KEYS, how="left")
    assert proj["stock"].notna().all(), "Missing stock for some pairs"
    used = proj.groupby(KEYS)["forecast_qty"].cumsum()
    proj["receipts"] = 0
    proj["projected_stock"] = (proj["stock"] - used).clip(lower=0)
    mean = proj.groupby(KEYS)["forecast_qty"].transform("mean")
    proj["months_of_cover"] = proj["projected_stock"] / mean.replace(0, np.nan)
    proj["above_max"] = proj["projected_stock"] > proj["max_stock"]
    proj.to_csv(OUT / "inventory_projection.csv", index=False)

    last = proj[proj["month"] == future[-1]]
    text = "\n".join([
        "HOLDOUT Jul-Dec 2024",
        scores(hold, ["model"]).round(4).to_string(index=False),
        f"Chosen mix WAPE: {score(picked)['WAPE']:.4f}",
        f"Seasonal naive WAPE: {score(base)['WAPE']:.4f}",
        f"Beats baseline: {score(picked)['WAPE'] < score(base)['WAPE']}",
        "", "MODEL BY CLASS", chosen.to_string(index=False),
        "", f"Forecast units Jan-Jun 2025: {fc['forecast_qty'].sum():,.0f}",
        f"Pairs above max in Jun 2025: {int(last['above_max'].sum())} of 180",
        f"Median months of cover: {last['months_of_cover'].median():,.0f}",
    ])
    (OUT / "week09_results.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
