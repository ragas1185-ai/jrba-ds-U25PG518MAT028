# JRBA Data Scientist Practical Assessment

**Project:** `jrba-ds-U25PG518MAT028`

This is a starter implementation prepared from the assessment PDF. The official starter-pack files
are not present in this bundle. Put the original `orders.csv`, `experiment.csv`, and
`weekly_orders.csv` in `data/`, and the original `stats_utils.py` in the project root before
attempting the final validation.

## Setup (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run from the repository root

| Command | Purpose |
|---|---|
| `python analysis.py` | Clean orders, print KPIs, run SQL and create Task 1 charts |
| `python abtest.py` | Analyse the checkout A/B test |
| `python forecast.py` | Fit and evaluate the weekly order forecast |
| `python -m pytest -v` | Run automated tests |

## Important status

The three CSV data files are intentionally not fabricated. The assessment says the official data
is embedded as PDF attachments. Open the PDF in Adobe Acrobat Reader or Firefox and save the
starter-pack ZIP (or ask the placement officer for it). Keep the CSV files unchanged.

`stats_utils.py` below contains the six corrections described in the assessment, but the original
starter version must first be committed unchanged for the required debugging/commit-history marks.
Do not present this bundle as a completed or validated submission.
