"""Generate FAKE data so you can test that the code runs before using real RBI data.

!! These numbers are simulated. They are NOT RBI data and say nothing about the
!! real world. A known relationship is planted on purpose (GNPA responds to
!! credit growth two years earlier) so the tests can check the pipeline
!! recovers it. Never put results from this data in an application.

Usage:  python scripts/make_synthetic.py [output_dir]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SECTORS = {  # sector: (starting credit in crore, mean growth %, baseline GNPA %)
    "Agriculture": (1_000_000, 12.0, 6.0),
    "Industry": (2_500_000, 8.0, 5.0),
    "Services": (2_000_000, 14.0, 3.0),
    "Personal Loans": (1_500_000, 16.0, 1.8),
}
TRUE_EFFECT = 0.10  # +1pp credit growth two years ago -> +0.10pp GNPA ratio
CREDIT_YEARS = range(2008, 2026)
GNPA_YEARS = range(2010, 2026)


def main(out_dir="data/sample"):
    rng = np.random.default_rng(42)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    macro = pd.DataFrame({
        "year": list(GNPA_YEARS),
        "gdp_growth": np.round(rng.normal(6.5, 1.5, len(GNPA_YEARS)), 2),
        "repo_rate": np.round(np.clip(6 + np.cumsum(rng.normal(0, 0.4, len(GNPA_YEARS))), 4, 8), 2),
    })
    macro.loc[macro.year == 2020, "gdp_growth"] = -5.0  # simulated shock year

    credit_rows, gnpa_rows = [], []
    for sector, (start, mean_g, base_npa) in SECTORS.items():
        level = start
        growth = {}
        for y in CREDIT_YEARS:
            g = mean_g + rng.normal(0, 4)
            growth[y] = g
            level = level * (1 + g / 100)
            credit_rows.append({"year": y, "sector": sector, "credit_crore": round(level)})
        for y in GNPA_YEARS:
            m = macro.set_index("year").loc[y]
            npa = (base_npa + TRUE_EFFECT * (growth[y - 2] - mean_g)
                   - 0.10 * (m.gdp_growth - 6.5) + 0.15 * (m.repo_rate - 6)
                   + rng.normal(0, 0.25))
            gnpa_rows.append({"year": y, "sector": sector, "gnpa_ratio": round(max(npa, 0.1), 2)})

    pd.DataFrame(credit_rows).to_csv(out / "credit.csv", index=False)
    pd.DataFrame(gnpa_rows).to_csv(out / "gnpa.csv", index=False)
    macro.to_csv(out / "macro.csv", index=False)
    (out / "SYNTHETIC.txt").write_text(
        "This folder contains SIMULATED data. It is not RBI data. Do not report results from it.\n"
    )
    print(f"Wrote synthetic data to {out}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
