"""Weekly hopping window mean and max of WTI crude oil prices (FRED DCOILWTICO).

Window size = 7 days (one week). Hop = 1 day. So a new one-week window starts every day,
and the windows overlap by 6 days. Each window reports the mean and the max price of the
trading days inside it. Days with no price (market holidays, '.' in FRED) are skipped.
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

WINDOW = pd.Timedelta("7D")  # one week
HOP = pd.Timedelta("1D")     # a new window every day


def load(path="data/DCOILWTICO.csv"):
    df = pd.read_csv(path, parse_dates=["DATE"], na_values=".")
    return df.set_index("DATE")["DCOILWTICO"].rename("price")


def hopping_windows(price, window=WINDOW, hop=HOP):
    """Build every window [start, start + 7 days) by hand, one start per day."""
    p = price.dropna()
    starts = pd.date_range(p.index[0], p.index[-1] - window + pd.Timedelta("1D"), freq=hop)
    rows = []
    for start in starts:
        end = start + window
        w = p[(p.index >= start) & (p.index < end)]
        if len(w):
            rows.append({"window_start": start, "window_end": end - pd.Timedelta("1D"),
                         "trading_days": len(w), "mean": round(w.mean(), 4), "max": w.max()})
    return pd.DataFrame(rows)


def check_with_rolling(price, windows):
    """pandas rolling('7D') at day t covers (t-7D, t] = the window that starts at t-6 days."""
    p = price.dropna().asfreq("D").dropna()
    roll = pd.DataFrame({"mean": p.rolling("7D").mean(), "max": p.rolling("7D").max()})
    w = windows.set_index("window_end")
    common = w.index.intersection(roll.index)
    return (np.allclose(w.loc[common, "mean"], roll.loc[common, "mean"], atol=1e-4)
            and np.allclose(w.loc[common, "max"], roll.loc[common, "max"]), len(common))


def main():
    price = load()
    windows = hopping_windows(price)
    ok, n_checked = check_with_rolling(price, windows)

    # One line per week for the summary: the windows that start on a Monday (Mon-Sun).
    weekly = windows[windows["window_start"].dt.day_of_week == 0].reset_index(drop=True)

    pd.set_option("display.max_rows", 60, "display.width", 120)
    print(f"DCOILWTICO: {price.notna().sum()} prices, {price.isna().sum()} missing days, "
          f"{price.index[0].date()} to {price.index[-1].date()}")
    print(f"Hopping window: size=7 days, hop=1 day -> {len(windows)} windows\n")
    print("First 10 hopping windows:")
    print(windows.head(10).to_string(index=False))
    print("\nLast 10 hopping windows:")
    print(windows.tail(10).to_string(index=False))
    print(f"\nOne window per week (Monday starts): {len(weekly)} weeks. Last 10:")
    print(weekly.tail(10).to_string(index=False))

    hi = windows.loc[windows["max"].idxmax()]
    lo = windows.loc[windows["mean"].idxmin()]
    print(f"\nHighest weekly max:  ${hi['max']:.2f} on {price.idxmax().date()} "
          f"(first window holding it: {hi['window_start'].date()} to {hi['window_end'].date()})")
    print(f"Lowest weekly mean:  ${lo['mean']:.2f} "
          f"(window {lo['window_start'].date()} to {lo['window_end'].date()}, "
          f"includes ${price.min():.2f} on {price.idxmin().date()})")
    yearly = weekly.groupby(weekly["window_start"].dt.year).agg(
        weeks=("mean", "size"), avg_weekly_mean=("mean", "mean"), top_weekly_max=("max", "max"))
    print("\nBy year (Monday-start weeks):")
    print(yearly.round(2).to_string())
    print(f"\nHand-built windows match pandas rolling('7D') on {n_checked} windows: {ok}")

    windows.to_csv("output/hopping_windows_7d_1d.csv", index=False)
    weekly.to_csv("output/weekly_mean_max.csv", index=False)

    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.plot(price.index, price, color="0.7", linewidth=0.8, label="Daily price")
    ax.plot(windows["window_end"], windows["mean"], linewidth=1.6, label="7-day hopping mean")
    ax.plot(windows["window_end"], windows["max"], linewidth=1.0, alpha=0.8,
            label="7-day hopping max")
    ax.axhline(0, color="black", linewidth=0.5)
    ax.set(title="WTI crude oil (DCOILWTICO): weekly hopping window, size 7 days, hop 1 day",
           xlabel="date (window end)", ylabel="dollars per barrel")
    ax.legend()
    fig.tight_layout()
    fig.savefig("output/wti_hopping_window.png", dpi=120)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
