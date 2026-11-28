"""Streamlit dashboard.  Run:  streamlit run app/dashboard.py"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from npa.features import build_panel  # noqa: E402
from npa.load import is_synthetic, load_config, load_data  # noqa: E402
from npa.models import fit_fe, robustness_table  # noqa: E402
from npa.plots import plot_credit_growth_by_sector, plot_gnpa_by_sector, plot_robustness  # noqa: E402
from npa.validate import has_errors, validate_all  # noqa: E402

st.set_page_config(page_title="Sector NPA analysis", layout="wide")
cfg = load_config(ROOT / "config.yaml")

st.title("Sector credit growth and asset quality")
data_dir = st.sidebar.text_input("Data folder", str(ROOT / "data" / "sample"))
lag = st.sidebar.slider("Credit growth lag (years)", 1, 3, cfg["defaults"]["lag"])
drop_covid = st.sidebar.checkbox("Exclude COVID years", value=False)

if is_synthetic(data_dir):
    st.warning("SYNTHETIC DATA: simulated numbers for testing the app. Not RBI data. Results mean nothing.")

try:
    data = load_data(data_dir)
except (FileNotFoundError, ValueError) as e:
    st.error(str(e))
    st.stop()

report = validate_all(data, cfg)
tab_checks, tab_trends, tab_model, tab_robust = st.tabs(["Data checks", "Trends", "Regression", "Robustness"])

with tab_checks:
    if len(report):
        st.dataframe(report, width="stretch")
    else:
        st.success("No issues found.")
if has_errors(report):
    st.error("Fix the ERRORs in 'Data checks' before the analysis can run.")
    st.stop()

panel = build_panel(data, max_lag=3)
controls = tuple(cfg["defaults"]["controls"])

with tab_trends:
    c1, c2 = st.columns(2)
    c1.pyplot(plot_gnpa_by_sector(panel))
    c2.pyplot(plot_credit_growth_by_sector(panel))

with tab_model:
    drop = tuple(cfg["covid_years"]) if drop_covid else ()
    res, x = fit_fe(panel, lag=lag, controls=controls, drop_years=drop)
    st.write(f"Outcome: GNPA ratio. Key regressor: `{x}`. Sector fixed effects, robust (HC1) standard errors. "
             "Read the coefficient as an association, not a causal effect.")
    st.code(res.summary().as_text())

with tab_robust:
    table = robustness_table(panel, covid_years=tuple(cfg["covid_years"]), controls=controls)
    st.pyplot(plot_robustness(table))
    st.dataframe(table.round(3), width="stretch")
    st.caption("All specifications are shown on purpose. Picking only the significant one would overstate the evidence.")
