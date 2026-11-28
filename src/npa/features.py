"""Turning the three tables into one sector-by-year panel.

Order of operations matters:
  1. compute credit growth on the FULL credit series (before merging),
     so the first GNPA year still has a growth value;
  2. create lags within each sector (never across sectors);
  3. only then merge with GNPA and macro data.
"""
import pandas as pd


def build_panel(data, max_lag=3):
    credit = data["credit"].sort_values(["sector", "year"]).copy()
    gnpa = data["gnpa"].copy()
    macro = data["macro"].copy()

    # Percentage growth of credit, year on year, within each sector.
    credit["credit_growth"] = credit.groupby("sector")["credit_crore"].pct_change() * 100

    # Lagged growth: credit_growth_l2 in year t is the growth recorded in year t-2.
    for k in range(1, max_lag + 1):
        credit[f"credit_growth_l{k}"] = credit.groupby("sector")["credit_growth"].shift(k)

    panel = gnpa.merge(credit, on=["year", "sector"], how="left").merge(macro, on="year", how="left")
    return panel.sort_values(["sector", "year"]).reset_index(drop=True)
