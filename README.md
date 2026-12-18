# Remittances, real exchange rates, and merchandise imports

[English](README.md) | [Tiếng Việt](README_VIE.md)

Panel data analysis from my undergraduate graduation thesis in International Economics at Foreign Trade University (2026). The study tests whether inward remittances (as a share of GDP) increase merchandise import volume through real effective exchange rate (REER) appreciation across 130+ economies from 2005 to 2024.

Read the full portfolio case study on [Notion](https://app.notion.com/p/416c7c48c666815e890ac960203165f1).

## Headline findings

- Real exchange rate to import volume (second link): A 1% stronger real exchange rate is linked to 0.238% higher merchandise import volume (`p = 0.0013`, country-cluster 95% range `0.093%` to `0.383%`, 2,468 country-years across 136 economies). The estimate holds when dropping one country at a time, trimming extreme values, excluding crisis years, and switching to a narrower 65-partner exchange rate basket.
- Direct remittance channel: Holding the real exchange rate, real GDP, financial efficiency, and private bank credit fixed, a 1 percentage-point rise in remittances as a share of GDP is linked to 1.05% higher merchandise import volume (`p = 0.0300` on the full import sample; `+1.02%`, `p = 0.0518` on the shared sample).
- Indirect channel through the real exchange rate: Inconclusive. On the shared sample of 2,311 country-years across 130 economies, the estimated indirect effect is `-0.105%` per percentage point of remittances/GDP, with a 999-draw paired country-bootstrap 95% range from `-0.307%` to `+0.040%`.
- Why the first link looks flat: Splitting the real exchange rate into nominal rates and relative prices (`ln REER = ln NEER + RP`) on the shared sample shows two opposing movements that cancel out. Remittances move positively with implied relative prices (`+1.29%`, `p = 0.007`) and negatively with the nominal effective exchange rate (`-1.73%`, `p = 0.012`).

![Two-way fixed-effects coefficients and uncertainty](figures/01_fe_uncertainty.png)

![Common-sample transmission estimates with paired bootstrap intervals](figures/02_transmission.png)

## Repository contents

This is a lightweight public showcase package with the cleaned analytical dataset, source notes, figures, and core estimation scripts. Raw third-party snapshots and the full thesis manuscript are excluded (blocked via `.gitignore`):

- `data/final.csv`: Cleaned country-year panel (5,500 potential rows across 220 economies, 2000 to 2024) with sample flags (`sample_q`, `sample_m`, `sample_common`).
- `data/bootstrap_plan.csv`: Fixed resampling schedule for the 999 paired country-cluster bootstrap draws.
- `docs/DATA_SOURCES.md`: Source catalogue and measurement decisions.
- `stata/run_thesis.do`: Stata 17 replication script covering diagnostics, country and year fixed effects, exchange-rate decomposition, bootstrap inference, robustness checks, and dynamic panel diagnostics.
- `python/`: Core Python scripts (`clean.py`, `estimators.py`, `bootstrap.py`, `plot_results.py`) used for panel validation, cross-checking, and chart generation.
- `figures/`: Saved figures used in the portfolio case study.

## Reproduction

In Stata 17, run `stata/run_thesis.do` from the repository root (the script checks for required SSC packages `xttest3`, `xtserial`, `xtcd2`, `xtscc`, and `xtabond2` and reads `data/final.csv` and `data/bootstrap_plan.csv`).

For the Python modules, install dependencies from `python/requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r python/requirements.txt
```

Dynamic panel checks (two-step system GMM) fail standard validity diagnostics (AR(2) `p < 0.001` in the main real exchange rate model; Hansen `p = 0.0152` in the main import model). All headline estimates are conditional within-economy associations and do not establish causality.
