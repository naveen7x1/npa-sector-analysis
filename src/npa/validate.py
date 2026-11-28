"""Data-quality checks.

Each check returns a list of issues. Levels:
  ERROR   - the analysis should not run until this is fixed
  WARNING - probably a problem; investigate and document your decision
  INFO    - worth knowing (e.g. a known classification break)

Why this file matters: how you handle breaks, gaps and coverage differences
is as important as the regression itself.
"""
import pandas as pd


def _issue(level, msg):
    return {"level": level, "message": msg}


def check_sectors(df, name, expected):
    found = set(df["sector"].unique())
    issues = []
    unknown = found - set(expected)
    missing = set(expected) - found
    if unknown:
        issues.append(_issue("ERROR", f"{name}: unexpected sector labels {sorted(unknown)} (check spelling vs config.yaml)"))
    if missing:
        issues.append(_issue("WARNING", f"{name}: no data for sectors {sorted(missing)}"))
    return issues


def check_duplicates(df, name, keys):
    n = int(df.duplicated(subset=keys).sum())
    return [_issue("ERROR", f"{name}: {n} duplicate rows for key {keys}")] if n else []


def check_missing(df, name):
    issues = []
    for col, n in df.isna().sum().items():
        if n:
            issues.append(_issue("WARNING", f"{name}: {n} missing values in '{col}'"))
    return issues


def check_ranges(credit, gnpa):
    issues = []
    if (credit["credit_crore"] <= 0).any():
        issues.append(_issue("ERROR", "credit: non-positive credit values found"))
    bad = gnpa[(gnpa["gnpa_ratio"] < 0) | (gnpa["gnpa_ratio"] > 100)]
    if len(bad):
        issues.append(_issue("ERROR", f"gnpa: {len(bad)} ratios outside 0-100 (are they in % and not fractions?)"))
    return issues


def check_gaps(df, name):
    """Lags use shift(), which assumes consecutive years. A gap silently breaks that."""
    issues = []
    for sector, g in df.groupby("sector"):
        years = sorted(g["year"].unique())
        if years and (years[-1] - years[0] + 1) != len(years):
            issues.append(_issue("ERROR", f"{name}: {sector} has gaps in years {years[0]}-{years[-1]}"))
    return issues


def check_jumps(credit, threshold_pct):
    issues = []
    c = credit.sort_values(["sector", "year"]).copy()
    c["chg"] = c.groupby("sector")["credit_crore"].pct_change() * 100
    for _, r in c[c["chg"].abs() > threshold_pct].iterrows():
        issues.append(_issue(
            "WARNING",
            f"credit: {r['sector']} {int(r['year'])} changed {r['chg']:.0f}% vs prior year - possible reclassification or definition change",
        ))
    return issues


def check_known_breaks(known_breaks):
    return [
        _issue("INFO", f"known break: {b['sector']} {b['year']} - {b['note']}")
        for b in (known_breaks or [])
    ]


def check_overlap(credit, gnpa, macro):
    issues = []
    gy = set(gnpa["year"])
    if not gy <= set(credit["year"]):
        issues.append(_issue("WARNING", f"gnpa years not covered by credit data: {sorted(gy - set(credit['year']))}"))
    if not gy <= set(macro["year"]):
        issues.append(_issue("WARNING", f"gnpa years not covered by macro data: {sorted(gy - set(macro['year']))}"))
    return issues


def validate_all(data, cfg):
    credit, gnpa, macro = data["credit"], data["gnpa"], data["macro"]
    sectors = cfg["sectors"]
    issues = []
    issues += check_sectors(credit, "credit", sectors)
    issues += check_sectors(gnpa, "gnpa", sectors)
    issues += check_duplicates(credit, "credit", ["year", "sector"])
    issues += check_duplicates(gnpa, "gnpa", ["year", "sector"])
    issues += check_duplicates(macro, "macro", ["year"])
    for name, df in [("credit", credit), ("gnpa", gnpa), ("macro", macro)]:
        issues += check_missing(df, name)
    issues += check_ranges(credit, gnpa)
    issues += check_gaps(credit, "credit")
    issues += check_gaps(gnpa, "gnpa")
    issues += check_jumps(credit, cfg.get("jump_threshold_pct", 40))
    issues += check_overlap(credit, gnpa, macro)
    issues += check_known_breaks(cfg.get("known_breaks"))
    return pd.DataFrame(issues, columns=["level", "message"])


def has_errors(report):
    return bool((report["level"] == "ERROR").any())
