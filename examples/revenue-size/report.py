"""Render the public monthly results without cloud access."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

folder = Path(__file__).parent
data = pd.read_csv(folder / "monthly.csv", parse_dates=["start", "end"])
assert data.start.iloc[1:].reset_index(drop=True).equals(data.end.iloc[:-1].reset_index(drop=True))
returns = data.set_index("end")[["strategy", "flat_exit_scenario", "benchmark"]]
assert returns.notna().all().all() and (returns > -1).all().all()
wealth = (1 + returns).cumprod() * 1_000_000
wealth.loc[data.start.iloc[0]] = 1_000_000
wealth.sort_index(inplace=True)
dd = wealth / wealth.cummax() - 1
fig, axes = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True, layout="constrained")
for col, label, color in [("strategy", "Strategy / missing exit: total loss", "#006b60"),
                          ("flat_exit_scenario", "Strategy / missing exit: flat", "#487eaa"),
                          ("benchmark", "0050 ETF", "#80572c")]:
    axes[0].plot(wealth.index, wealth[col] / 1e6, label=label, color=color)
    axes[1].plot(dd.index, 100 * dd[col], color=color)
    years = (wealth.index[-1] - wealth.index[0]).days / 365.2425
    trough = dd[col].idxmin()
    print(col, "PnL", round(wealth[col].iloc[-1] - 1e6), "CAGR", (wealth[col].iloc[-1]/1e6)**(1/years)-1,
          "MDD", dd[col].min(), "peak", wealth.loc[:trough, col].idxmax(), "trough", trough,
          "volatility", returns[col].std()*12**0.5, "positive", returns[col].gt(0).mean())
axes[0].legend(frameon=False)
axes[0].set_title("TWSE monthly revenue strategy | gross simulated performance", loc="left")
axes[0].set_ylabel("Wealth (NT$ millions)")
axes[1].set_ylabel("Drawdown (%)")
axes[1].set_xlabel("Rebalance date")
axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
for ax in axes:
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
fig.savefig(folder / "performance.png", dpi=155)
