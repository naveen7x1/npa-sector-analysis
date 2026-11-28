"""Loading the three input tables from a data folder.

Expected files (long format, one row per sector-year or per year):
  credit.csv : year, sector, credit_crore   (outstanding bank credit by sector)
  gnpa.csv   : year, sector, gnpa_ratio     (gross NPA ratio in %, by sector)
  macro.csv  : year, gdp_growth, repo_rate  (both in %, one row per year)

You create these CSVs yourself from the RBI tables. Keeping the model code
separate from the raw-data cleaning is deliberate: the cleaning is the part
you must be able to explain and defend.
"""
from pathlib import Path

import pandas as pd
import yaml

REQUIRED_COLUMNS = {
    "credit.csv": ["year", "sector", "credit_crore"],
    "gnpa.csv": ["year", "sector", "gnpa_ratio"],
    "macro.csv": ["year", "gdp_growth", "repo_rate"],
}


def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_synthetic(data_dir):
    """The synthetic generator drops a SYNTHETIC.txt marker in its folder."""
    return (Path(data_dir) / "SYNTHETIC.txt").exists()


def load_data(data_dir):
    """Return {'credit': df, 'gnpa': df, 'macro': df}. Fails early with a clear message."""
    data_dir = Path(data_dir)
    out = {}
    for filename, cols in REQUIRED_COLUMNS.items():
        path = data_dir / filename
        if not path.exists():
            raise FileNotFoundError(
                f"Missing {path}. See data/raw/README.md for the expected format."
            )
        df = pd.read_csv(path)
        df.columns = [c.strip() for c in df.columns]
        missing = [c for c in cols if c not in df.columns]
        if missing:
            raise ValueError(f"{filename} is missing columns: {missing}")
        if "sector" in df.columns:
            df["sector"] = df["sector"].astype(str).str.strip()
        out[filename.replace(".csv", "")] = df
    return out
