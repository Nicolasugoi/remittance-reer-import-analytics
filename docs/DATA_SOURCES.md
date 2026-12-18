# Data sources and measurement notes

The panel covers 220 current and historical economies and territories across 2000 to 2024 (5,500 potential country-years, frozen on 5 November 2026). Complete-case regression samples begin in 2005 because merchandise import volume and terms-of-trade coverage in the supplied files starts in 2005.

| Source | Provider reference | Use and caveat |
| --- | --- | --- |
| World Development Indicators (WDI) | [World Bank WDI](https://databank.worldbank.org/source/world-development-indicators) | Merchandise import volume (`TM.QTY.MRCH.XD.WD`), real GDP, real GDP per capita, government consumption, trade openness, terms of trade, bank credit |
| Goods and services imports | [WDI indicator metadata](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NE.IMP.GNFS.KD) | Kept separate from merchandise import volume; not used as a drop-in substitute |
| Remittances | [World Bank KNOMAD](https://datacatalog.worldbank.org/search/dataset/0066146/knomad) | September 2025 workbook matched 4,323 supplied positive values within rounding and mapped 677 supplied nulls to workbook zeros |
| Effective exchange rates | [Bruegel / Darvas datasets](https://www.darvas.online/datasets) | Annual 170-partner (broad) and 65-partner (narrow) REER and NEER indices (2007 = 100); higher values mean appreciation |
| Financial institution efficiency | [World Bank FinData methodology](https://data.worldbank.org/collections/findata/methodology) | Scaled 0 to 100 in source files, divided by 100 and centered at 0.5 (`C`); valid zero values retained |
| Exchange-rate regimes | [Ilzetzki, Reinhart and Rogoff (IRR)](https://www.ilzetzki.com/irr-data) | October 2026 Beta classification used for regime checks (free-falling code 5 exclusion) |
| Country groupings | Prepared IMF and World Bank CSVs | Used for descriptive grouping and EMDE checks (through 2023); copied historical labels flagged in the panel |

## Key measurement decisions

- Remittance nulls stay missing: matching 677 supplied nulls to zeros in the KNOMAD workbook confirms where they came from, not whether those zeros represent zero remittances or missing reports.
- China's remittance series comes from a single revised KNOMAD vintage, so no artificial 2025 break dummy was added.
- Sixty suspect Venezuela control cells across 2000 to 2011 were set to missing in the main REER equation while preserving an as-supplied check.
- Exact calendar lags are used throughout: a gap in a country's timeline never becomes a one-year lag.
- Vietnam's WDI private bank credit series is missing in 2023 and 2024. The credit-augmented import model keeps exact keys (Vietnam through 2022), while a no-credit sensitivity restores Vietnam's 2023 and 2024 observations separately.
- `data/final.csv` is the cleaned analytical panel used in the final Stata 17 estimates (`stata/run_analysis.do`). Raw third-party source files are excluded from this repository and remain subject to their respective provider terms.
