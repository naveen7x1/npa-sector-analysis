# Collecting the real data (start here)

Goal: three CSVs in this folder (`credit.csv`, `gnpa.csv`, `macro.csv`) plus a `SOURCES.csv` log.
Blank templates are in `templates/`. Copy them here, then fill them in.

**Rule: every number you type gets one line in `SOURCES.csv`** (publication, table or chart, page, date retrieved, notes).
It takes a few extra minutes and it is what lets you defend the data in an interview.

## What to collect, and where it lives
Found through RBI's own publications; confirm each location yourself, because RBI reorganises its site.

| File | Series | Where to look |
|------|--------|---------------|
| `gnpa.csv` | GNPA ratio (%) by sector: Agriculture, Industry, Services, Personal Loans | **Financial Stability Report** (June and December issues), Chapter II, section "Sectoral Asset Quality", Chart 2.3(a) "Sector-wise GNPA ratio and stressed advances ratio". Use the **March** values from the June reports. |
| `credit.csv` | Outstanding credit by sector, in Rs crore | **Report on Trend and Progress of Banking in India**, appendix table "Sectoral Deployment of Bank Credit" (each report shows two year-ends with growth rates). Use March values. |
| `macro.csv` | Real GDP growth (%), repo rate at fiscal year-end (%) | RBI Handbook of Statistics on the Indian Economy, or the Database on Indian Economy (DBIE). Pick one source and keep it for all years. |

Target: **March 2015 to March 2025**, so about 10 years x 4 sectors = ~40 GNPA rows. You also need credit levels for the **two or three years before** your first GNPA year, so lagged growth exists (start credit at 2012).

## Format
- `year` = calendar year in which the fiscal year ends (March 2025 -> 2025).
- `gnpa_ratio` in percent (6.1, not 0.061).
- `sector` must be exactly: `Agriculture`, `Industry`, `Services`, `Personal Loans`.
- No gaps in years inside a sector. Validation treats a gap as an error.

## Check each figure against a second source
Spot checks from press coverage of the FSR (secondary sources, so confirm against the report itself):
- March 2025: Agriculture about 6.1%, Industry 2.3%, Services 2.0%, Personal Loans 1.2%.
- March 2024: Agriculture about 6.2%, Personal Loans about 1.2%.

For credit, check the growth rate: `(this year / last year - 1) x 100` should match the growth column printed in the report table (for example, agriculture credit in one appendix table rises from 20,71,251 to 22,87,060 crore, a printed growth of about 10.4%; verify which years those columns are).

## Comparability traps (write each one up in your methods note)
1. **Different bank coverage.** The FSR sectoral series and the Trend and Progress table may not cover the same banks (for example, regional rural banks are excluded in some FSR tables, and the sectoral credit return covers select banks). Read the footnotes of each table and record the coverage.
2. **Mergers.** The December 2024 FSR warns that data may not be comparable to periods before a bank merger. Find the exact wording and date, then decide: add a break dummy, or drop that year as a robustness check.
3. **Gold-loan reclassification.** From May 2024 some agricultural loans were moved to personal loans, which can shift both credit and NPAs between two of your sectors.
4. **Revisions.** The same March figure can differ between a report and the next year's report. Use one consistent vintage (first published, or latest), and say which.
5. **Ratio definitions.** Make sure you take the *gross* NPA ratio, not the stressed advances ratio or net NPA ratio, which appear in the same chart.

## Then run it
```bash
cp templates/*.csv .        # if you haven't already
python scripts/run_analysis.py --data-dir data/raw
```
If validation prints ERRORs, fix the data first. Send me the validation report and the first results and we'll go through them together.
