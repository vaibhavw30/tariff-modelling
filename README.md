# Liberation Day and After

Structural breaks in U.S. equity sector correlations following the April 2, 2025 tariff announcement. Quant mentorship final project.

## Data

All CSVs are pre-downloaded in `data/`, so the notebook runs offline with no API keys.

- 11 GICS sector SPDR ETFs plus SPY from Yahoo Finance, Jan 2 2025 through Apr 17 2026 (323 trading days)
- VIX, 10Y and 2Y Treasury yields, Fed Funds Rate, and the 10Y-2Y spread from FRED

If you want to re-fetch from source, copy `.env.example` to `.env`, add a free FRED API key, and clear `data/raw/`.

## Run

```
pip install -r requirements.txt
jupyter notebook notebooks/tariff_shock_analysis.ipynb
```

## Structure

```
data/          pre-downloaded raw and processed CSVs
notebooks/     main analysis notebook
src/           config, data loader, shared utilities
```

Vaibhav Wudaru | Georgia Tech | April 2026
