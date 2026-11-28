import importlib.util
from pathlib import Path

import pandas as pd
import pytest

from npa.features import build_panel
from npa.load import load_config, load_data
from npa.models import fit_fe, robustness_table
from npa.validate import has_errors, validate_all

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def synthetic_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("synthetic")
    spec = importlib.util.spec_from_file_location("make_synthetic", ROOT / "scripts" / "make_synthetic.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main(str(d))
    return d


@pytest.fixture(scope="module")
def cfg():
    return load_config(ROOT / "config.yaml")


def test_synthetic_data_passes_validation(synthetic_dir, cfg):
    report = validate_all(load_data(synthetic_dir), cfg)
    assert not has_errors(report)


def test_checked_in_sample_passes_validation(cfg):
    report = validate_all(load_data(ROOT / "data" / "sample"), cfg)
    assert not has_errors(report)


def test_lag_is_computed_within_sector(synthetic_dir):
    panel = build_panel(load_data(synthetic_dir), max_lag=3)
    one = panel[(panel.sector == "Industry") & (panel.year == 2015)].iloc[0]
    prev = panel[(panel.sector == "Industry") & (panel.year == 2014)].iloc[0]
    assert one["credit_growth_l1"] == pytest.approx(prev["credit_growth"])


def test_model_recovers_planted_positive_effect(synthetic_dir):
    panel = build_panel(load_data(synthetic_dir), max_lag=3)
    res, x = fit_fe(panel, lag=2)
    # The generator plants +0.10 at lag 2. Allow a wide tolerance: small sample.
    assert 0.03 < res.params[x] < 0.20
    assert res.pvalues[x] < 0.05


def test_robustness_table_shape(synthetic_dir):
    panel = build_panel(load_data(synthetic_dir), max_lag=3)
    assert len(robustness_table(panel)) == 6


def test_validation_catches_bad_data(synthetic_dir, cfg):
    data = load_data(synthetic_dir)
    data["gnpa"] = pd.concat([data["gnpa"], data["gnpa"].iloc[[0]]])  # duplicate row
    data["gnpa"].loc[data["gnpa"].index[1], "gnpa_ratio"] = 250  # impossible ratio
    report = validate_all(data, cfg)
    msgs = " ".join(report["message"])
    assert has_errors(report)
    assert "duplicate" in msgs and "outside 0-100" in msgs


def test_validation_catches_year_gap(synthetic_dir, cfg):
    data = load_data(synthetic_dir)
    data["credit"] = data["credit"][~((data["credit"].sector == "Personal Loans") & (data["credit"].year == 2015))]
    assert "gaps" in " ".join(validate_all(data, cfg)["message"])
