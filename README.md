# Hopping Window: WTI Crude Oil Prices (weekly mean and max)

CMPE 256 (Recommender Systems). This repo uses a **hopping window** to get the **weekly mean and max** of crude oil prices.

**Data:** Crude Oil Prices: West Texas Intermediate (WTI), Cushing, Oklahoma ([FRED `DCOILWTICO`](https://fred.stlouisfed.org/series/DCOILWTICO)). Units: dollars per barrel. Frequency: daily (trading days). Range: 2019-10-28 to 2024-10-28. 1,253 prices, 53 blank days (market holidays).

![Daily price with 7-day hopping mean and max](output/wti_hopping_window.png)

## The hopping window

| Setting | Value | Meaning |
|---|---|---|
| Window size | **7 days** | each window is one week |
| Hop | **1 day** | a new one-week window starts every day |
| Overlap | 6 days | each price is in up to 7 windows |
| Aggregates | **mean, max** | of the trading-day prices in the window |

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    title Weekly hopping windows (size 7 days, hop 1 day)
    section Windows
    W1 Oct 28 - Nov 03 · mean 55.17 · max 56.04 :2019-10-28, 7d
    W2 Oct 29 - Nov 04 · mean 55.32 · max 56.33 :2019-10-29, 7d
    W3 Oct 30 - Nov 05 · mean 55.66 · max 57.04 :2019-10-30, 7d
    W4 Oct 31 - Nov 06 · mean 55.92 · max 57.04 :2019-10-31, 7d
```

```mermaid
flowchart LR
    A[(DCOILWTICO.csv<br/>daily price, '.' = no trade)] --> B[Drop blank days<br/>1,253 prices]
    B --> C[Start a window every day<br/>keep prices in start ... start+6 days]
    C --> D[mean and max<br/>per window]
    D --> E[(hopping_windows_7d_1d.csv<br/>1,822 windows)]
    D --> F[(weekly_mean_max.csv<br/>Monday-start windows, 261 weeks)]
    D --> G[Check vs pandas rolling 7D]
```

- Windows use **calendar days**, not rows. A week is 7 calendar days, so it holds about 5 trading days. Weekends and holidays have no price, so they are skipped.
- The script builds each window by hand. It then checks the result against `pandas rolling('7D')`, which does the same thing in one line. All 1,248 shared windows match.

## Results

Full output: [`output/run_log.txt`](output/run_log.txt). Every window: [`output/hopping_windows_7d_1d.csv`](output/hopping_windows_7d_1d.csv) (1,822 rows). One row per week: [`output/weekly_mean_max.csv`](output/weekly_mean_max.csv) (261 rows).

**First hopping windows** (one starts each day):

| window_start | window_end | trading days | mean | max |
|---|---|---|---|---|
| 2019-10-28 | 2019-11-03 | 5 | 55.17 | 56.04 |
| 2019-10-29 | 2019-11-04 | 5 | 55.32 | 56.33 |
| 2019-10-30 | 2019-11-05 | 5 | 55.66 | 57.04 |
| 2019-10-31 | 2019-11-06 | 5 | 55.92 | 57.04 |
| 2019-11-01 | 2019-11-07 | 5 | 56.49 | 57.04 |

**Last 6 weeks** (windows that start on a Monday):

| week (Mon to Sun) | trading days | mean | max |
|---|---|---|---|
| 2024-09-16 to 09-22 | 5 | 72.14 | 72.86 |
| 2024-09-23 to 09-29 | 5 | 70.22 | 72.34 |
| 2024-09-30 to 10-06 | 5 | 71.83 | 74.93 |
| 2024-10-07 to 10-13 | 5 | 75.69 | 77.76 |
| 2024-10-14 to 10-20 | 4 | 70.81 | 71.26 |
| 2024-10-21 to 10-27 | 5 | 71.59 | 72.84 |

**By year** (Monday-start weeks):

| Year | Weeks | Average weekly mean | Highest weekly max |
|---|---|---|---|
| 2019 (from Oct 28) | 10 | 58.44 | 63.00 |
| 2020 | 52 | 39.13 | 63.27 |
| 2021 | 52 | 68.13 | 85.64 |
| 2022 | 52 | 94.89 | **123.64** |
| 2023 | 52 | 77.55 | 93.67 |
| 2024 (to Oct 27) | 43 | 78.03 | 87.69 |

## What the windows show

- **Highest weekly max: $123.64** (2022-03-08). This was right after Russia invaded Ukraine.
- **Lowest weekly mean: $3.32** (window 2020-04-18 to 2020-04-24). That window has the **−$36.98** price of 2020-04-20, the day WTI went below zero in the COVID crash. It is real data, so I kept it.
- **Mean vs max:** the max line is always on or above the mean line. The gap is large in fast markets (2020, 2022) and small in quiet ones (2023–2024).
- **Why hop 1 day:** with a 1-day hop, each day gets a fresh "last 7 days" number. A 7-day hop would give a tumbling window (no overlap) with only 1 number per week. The Monday-start table is that view, taken from the same windows.

## Run it

Needs Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python wti_hopping_window.py
```

## Files

```
wti_hopping_window.py              all code: load → hopping windows → check → save
data/DCOILWTICO.csv                course data (FRED)
output/run_log.txt                 console output
output/hopping_windows_7d_1d.csv   every window: start, end, trading days, mean, max
output/weekly_mean_max.csv         Monday-start windows (one per week)
output/wti_hopping_window.png      chart
```

Data: U.S. Energy Information Administration, retrieved from FRED, Federal Reserve Bank of St. Louis.
