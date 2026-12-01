"""Form long-only portfolios from information available before the entry session."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("inputs", type=Path)
args = parser.parse_args()
panel = pd.read_csv(args.inputs / "panel.csv", dtype={"ticker": str})
roster = pd.read_csv(args.inputs / "roster.csv", dtype={"ticker": str})
assert not panel.duplicated(["signal_date", "ticker"]).any()
assert not roster.duplicated(["signal_date", "ticker"]).any()
assert set(panel.signal_date) == set(roster.signal_date)

def quintile(values):
    # Rows are sorted by ticker before ranking to resolve exact ties.
    ranks = values.rank(method="first") - 1
    return (5 * ranks // len(values)).astype(int) + 1

records = []
for signal, day in panel.groupby("signal_date", sort=True):
    entry, exit_day = day.entry_date.iloc[0], day.exit_date.iloc[0]
    assert day.entry_date.nunique() == day.exit_date.nunique() == 1
    assert signal < entry < exit_day
    if records:
        assert records[-1]["end"] == entry
    benchmark, = day[day.ticker.eq("0050")].itertuples(index=False)
    assert benchmark.entry_price > 0 and benchmark.exit_price > 0
    universe = roster.loc[roster.signal_date.eq(signal), "ticker"]
    members = day[day.ticker.isin(universe)].sort_values("ticker")
    prev_month = str(pd.Period(entry, freq="M") - 1)
    valid = (members.revenue_month.eq(prev_month)
             & members.revenue_aligned_date.fillna("9999").le(signal)
             & members.revenue_prior_year.gt(0)
             & np.isfinite(members.yoy_growth)
             & np.isfinite(members.market_cap) & members.market_cap.gt(0))
    eligible = members[valid].copy()
    eligible["size"] = quintile(eligible.market_cap)
    picks = eligible[quintile(eligible.yoy_growth).eq(5)].copy()
    entry_ok = picks.entry_price.gt(0) & np.isfinite(picks.entry_price)
    exit_ok = picks.exit_price.gt(0) & np.isfinite(picks.exit_price)
    picks["ret"] = 0.0
    picks.loc[entry_ok, "ret"] = -1.0
    observed = entry_ok & exit_ok
    picks.loc[observed, "ret"] = picks.loc[observed, "exit_price"] / picks.loc[observed, "entry_price"] - 1
    picks["flat_exit_ret"] = picks.ret.mask(entry_ok & ~exit_ok, 0.0)
    sleeve_returns = picks.groupby("size")[["ret", "flat_exit_ret"]].mean().reindex(range(1, 6), fill_value=0.0)
    records.append(dict(signal=signal, start=entry, end=exit_day, universe=len(universe),
                        panel_matches=len(members), eligible=len(eligible), selected=len(picks),
                        missing_entry=int((~entry_ok).sum()), missing_exit=int((entry_ok & ~exit_ok).sum()),
                        strategy=sleeve_returns.ret.mean(), flat_exit_scenario=sleeve_returns.flat_exit_ret.mean(),
                        benchmark=benchmark.exit_price / benchmark.entry_price - 1))
pd.DataFrame(records).to_csv(Path(__file__).with_name("monthly.csv"), index=False)
