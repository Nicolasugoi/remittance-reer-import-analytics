# Remittances, real exchange rates, and merchandise imports

[English](README.md) | [Tiếng Việt](README_VIE.md)

Cross-country panel data study (2026) testing whether inward remittances (as a share of GDP) increase merchandise import volume through real exchange rate appreciation across 130+ economies from 2005 to 2024.

Read the full portfolio case study on [Notion](https://app.notion.com/p/416c7c48c666815e890ac960203165f1).

## Headline findings

- Real exchange rate to imports: A 1% stronger real exchange rate links to 0.238% higher import volume (`p = 0.0013`, 95% range `0.093%` to `0.383%`; 2,468 country-years, 136 economies), holding across leave-one-country-out, trimming, crisis, and 65-partner checks.
- Direct remittance link: Holding the real exchange rate, real GDP, financial efficiency, and bank credit fixed, +1 percentage point in remittances/GDP links to +1.05% import volume (`p = 0.0300`; `+1.02%`, `p = 0.0518` on the shared sample).
- Indirect channel via exchange rate: Inconclusive on the 2,311 shared country-years (130 economies), at `-0.105%` per percentage point of remittances/GDP (999-draw country-bootstrap 95% range `-0.307%` to `+0.040%`).
- Why the first link looks flat: Splitting the real exchange rate into nominal rates and relative prices reveals opposing moves that cancel out: relative prices rise (`+1.29%`, `p = 0.007`) while the nominal exchange rate falls (`-1.73%`, `p = 0.012`).

![Two-way fixed-effects coefficients and uncertainty](figures/01_fe_uncertainty.png)

![Common-sample transmission estimates with paired bootstrap intervals](figures/02_transmission.png)

## Repository contents

Lightweight showcase package with the cleaned panel, source notes, figures, and core scripts (raw third-party snapshots and the full write-up are excluded via `.gitignore`):

- `data/final.csv`: Cleaned panel (5,500 potential rows across 220 economies, 2000-2024) with sample flags.
- `data/bootstrap_plan.csv`: Fixed schedule for the 999 paired country-bootstrap draws.
- `docs/DATA_SOURCES.md`: Data sources and measurement rules.
- `stata/run_analysis.do`: Stata 17 script for diagnostics, fixed effects, decomposition, bootstrap, and robustness checks.
- `python/`: Core scripts (`clean.py`, `estimators.py`, `bootstrap.py`, `plot_results.py`) for validation, cross-checks, and charts.
- `figures/`: Saved PNG figures used in the Notion case study.

## Reproduction and scope

In Stata 17, run `stata/run_analysis.do` from the repo root (installs any missing SSC packages and reads `data/final.csv` and `data/bootstrap_plan.csv`). For Python modules, install `python/requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r python/requirements.txt
```

Dynamic panel checks fail validity tests (second-order autocorrelation `p < 0.001` in the main exchange-rate model; Hansen `p = 0.0152` in the main import model). All estimates are conditional within-economy associations and do not establish causality.
