"""Run the full pipeline: load -> validate -> build panel -> regress -> save tables and charts.

Usage:
  python scripts/run_analysis.py --data-dir data/raw --lag 2
  python scripts/run_analysis.py --data-dir data/sample      (fake data, for testing only)
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from npa.features import build_panel  # noqa: E402
from npa.load import is_synthetic, load_config, load_data  # noqa: E402
from npa.models import fit_fe, robustness_table  # noqa: E402
from npa.plots import plot_credit_growth_by_sector, plot_gnpa_by_sector, plot_robustness  # noqa: E402
from npa.validate import has_errors, validate_all  # noqa: E402


def main():
    cfg = load_config(ROOT / "config.yaml")
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", default="data/raw")
    p.add_argument("--lag", type=int, default=cfg["defaults"]["lag"])
    p.add_argument("--out-dir", default="outputs")
    args = p.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    if is_synthetic(args.data_dir):
        print("=" * 70)
        print("SYNTHETIC DATA - results below are meaningless. Testing the code only.")
        print("=" * 70)

    data = load_data(args.data_dir)
    report = validate_all(data, cfg)
    print("\nDATA CHECKS")
    print(report.to_string(index=False) if len(report) else "No issues found.")
    report.to_csv(out / "validation_report.csv", index=False)
    if has_errors(report):
        sys.exit("\nFix the ERRORs above before running the analysis.")

    panel = build_panel(data, max_lag=3)
    panel.to_csv(out / "panel.csv", index=False)

    res, x = fit_fe(panel, lag=args.lag, controls=tuple(cfg["defaults"]["controls"]))
    print(f"\nMAIN MODEL (lag {args.lag})\n")
    print(res.summary())

    table = robustness_table(panel, covid_years=tuple(cfg["covid_years"]),
                             controls=tuple(cfg["defaults"]["controls"]))
    table.to_csv(out / "robustness.csv", index=False)
    print("\nROBUSTNESS (report all rows, not just the best one)\n")
    print(table.round(3).to_string(index=False))

    plot_gnpa_by_sector(panel).savefig(out / "gnpa_by_sector.png", dpi=150)
    plot_credit_growth_by_sector(panel).savefig(out / "credit_growth_by_sector.png", dpi=150)
    plot_robustness(table).savefig(out / "robustness.png", dpi=150)
    print(f"\nSaved tables and charts to {out}/")


if __name__ == "__main__":
    main()
