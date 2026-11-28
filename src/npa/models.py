"""Panel regression with sector fixed effects.

Main specification (for one chosen lag k):

    gnpa_ratio[s,t] = a_s + b * credit_growth[s,t-k] + c1*gdp_growth[t] + c2*repo_rate[t] + e[s,t]

 - a_s (sector fixed effects) absorb permanent differences between sectors,
   e.g. agriculture is structurally riskier than services.
 - b is the quantity of interest: is faster past credit growth associated
   with a higher NPA ratio later?
 - Standard errors are heteroskedasticity-robust (HC1). With only ~4 sectors,
   clustering by sector is unreliable, so state this limitation in your note.

What this does NOT give you: causation. Reverse causality (banks lend more to
sectors they expect to do well) and omitted variables are real problems.
Use the words "is associated with" / "predicts", not "causes".

Also avoided on purpose: a lagged dependent variable with fixed effects.
In short panels that creates Nickell bias, which is a known textbook issue.
"""
import pandas as pd
import statsmodels.formula.api as smf


def fit_fe(panel, lag=2, outcome="gnpa_ratio", controls=("gdp_growth", "repo_rate"), drop_years=()):
    x = f"credit_growth_l{lag}"
    d = panel.copy()
    if drop_years:
        d = d[~d["year"].isin(list(drop_years))]
    d = d.dropna(subset=[outcome, x, "sector", *controls])
    formula = f"{outcome} ~ {x} + " + " + ".join(controls) + " + C(sector)"
    result = smf.ols(formula, data=d).fit(cov_type="HC1")
    return result, x


def coef_row(result, x, label):
    ci = result.conf_int().loc[x]
    return {
        "spec": label,
        "coef": result.params[x],
        "std_err": result.bse[x],
        "p_value": result.pvalues[x],
        "ci_low": ci[0],
        "ci_high": ci[1],
        "n_obs": int(result.nobs),
        "r_squared": result.rsquared,
    }


def robustness_table(panel, lags=(1, 2, 3), covid_years=(2020, 2021), controls=("gdp_growth", "repo_rate")):
    """Same model, different lags, with and without COVID years.

    Remember: the more specifications you look at, the more likely one looks
    'significant' by chance. Report ALL rows, not just the best one.
    """
    rows = []
    for lag in lags:
        for label, drop in [("all years", ()), ("excl. COVID years", tuple(covid_years))]:
            res, x = fit_fe(panel, lag=lag, controls=controls, drop_years=drop)
            rows.append(coef_row(res, x, f"lag {lag}, {label}"))
    return pd.DataFrame(rows)
