# Sector credit growth and asset quality (India)

Does faster bank credit growth in a sector predict higher gross NPA ratios in that sector a few years later?
This repo is a small, reproducible pipeline to investigate that with public RBI data: data loading, data-quality checks, a sector fixed-effects panel regression with robustness checks, and a Streamlit dashboard.

## Status (read this first)
- The code is tested **only on simulated data** (`data/sample/`, flagged `SYNTHETIC.txt`). The simulated data has a planted relationship so the tests can check that the pipeline recovers it. It says nothing about the real world.
- **No real RBI data is included.** You collect it yourself (see `data/raw/README.md`).
- There are **no real findings yet**. Do not quote results until you have run this on real data and can explain every step.

## Quick start
```bash
pip install -r requirements.txt
python scripts/make_synthetic.py data/sample      # fake data, to check that everything runs
pytest                                            # 6 tests
python scripts/run_analysis.py --data-dir data/sample
streamlit run app/dashboard.py
```
With real data: put the three CSVs in `data/raw/` and run
`python scripts/run_analysis.py --data-dir data/raw --lag 2`.

## Layout
```
config.yaml            sectors, known breaks, default lag and controls
data/raw/              your real CSVs (format in data/raw/README.md)
data/sample/           simulated data
src/npa/load.py        reads and checks the CSV files
src/npa/validate.py    data-quality checks (gaps, duplicates, jumps, known breaks)
src/npa/features.py    credit growth and within-sector lags, merged panel
src/npa/models.py      fixed-effects regression and robustness table
src/npa/plots.py       charts
scripts/run_analysis.py  end-to-end run, saves tables and charts to outputs/
app/dashboard.py       Streamlit dashboard
tests/                 pytest checks
docs/methods_note_template.md   skeleton for the write-up
```

## Method in one paragraph
For sector *s* and year *t*: `gnpa_ratio = a_s + b * credit_growth(t-k) + c1 * gdp_growth + c2 * repo_rate + error`, with sector fixed effects `a_s` and heteroskedasticity-robust standard errors. The coefficient `b` is read as an **association**, not a causal effect. The robustness table runs lags 1 to 3, with and without COVID years, and the dashboard shows all of them.

## Known limitations (put these in your note)
- Few sectors and annual data mean few observations, so keep models simple and expect wide confidence intervals.
- Reverse causality: banks may lend more to sectors they expect to do well.
- Sector aggregates hide differences between banks.
- Classification and coverage changes (for example the reclassification of some agricultural loans into gold-jewellery loans under retail, noted by RBI) can create artificial jumps.
- Looking at several specifications raises the chance that one looks significant by luck, so report all of them.
- Clustering standard errors by sector is not reliable with about four sectors, which is why robust (HC1) errors are used instead.

## Make it yours (do these before you list it on a resume)
1. Change the lag and the controls in `config.yaml`, and explain how the result changes.
2. Add one new control variable and one new sector, updating the validation checks.
3. Handle one real break in the data (dummy variable or dropping the year) and justify it.
4. Split by bank group (public vs private) if the data allows it.

## Questions you should be able to answer in an interview
- Why fixed effects here, and what do they absorb?
- Why lag credit growth, and why did you choose that lag?
- What would a random-effects model assume, and is that plausible?
- Why not include last year's NPA ratio as a regressor?
- What are the data limitations, and how did you check for breaks?
- What can and can't you conclude from the coefficient?
