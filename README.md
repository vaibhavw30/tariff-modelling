# Liberation Day and After: Structural Breaks in U.S. Sector Correlations Following the April 2025 Tariff Shock

## Overview

This project analyzes how the April 2, 2025 "Liberation Day" tariff announcement reshaped U.S. equity sector dynamics. It tests whether the shock produced a durable structural break in sector correlations, volatility persistence, and factor loadings across the 11 GICS sector SPDR ETFs, using a stack of structural break tests (Chow, QLR), volatility models (GARCH), dimensionality reduction (PCA), and rolling regression methods.

## Data

- **Primary:** 11 GICS sector SPDR ETFs (XLK, XLF, XLI, XLE, XLP, XLY, XLV, XLU, XLB, XLRE, XLC) plus SPY as a benchmark, from Yahoo Finance. Daily adjusted close prices, January 2 2025 through April 17 2026 (323 trading days).
- **Supplementary:** VIX, 10Y and 2Y Treasury yields, Fed Funds Rate, and the 10Y–2Y yield spread from FRED.
- All data is pre-downloaded to `data/raw/` and cleaned versions are committed to `data/processed/`. **No API keys are required to run the notebook.**

## Repository structure

```
tariff-shock-analysis/
├── data/
│   ├── raw/                # pre-downloaded Yahoo Finance and FRED CSVs
│   └── processed/          # cleaned CSVs loaded directly by the notebook
├── notebooks/
│   └── tariff_shock_analysis.ipynb
├── src/
│   ├── config.py           # tickers, dates, regime boundaries, colors
│   ├── data_loader.py      # cache-first data loading and validation
│   └── utils.py            # shared plotting and regime-labeling helpers
├── requirements.txt
├── .env.example
└── README.md
```

## How to run

```bash
git clone <repo-url>
cd tariff-shock-analysis
pip install -r requirements.txt
jupyter notebook notebooks/tariff_shock_analysis.ipynb
```

The notebook loads directly from the committed CSVs in `data/processed/`, so it executes end-to-end without network access. If you want to re-fetch fresh data from source, copy `.env.example` to `.env`, add a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html), and delete the files in `data/raw/` before running.

## Methods

ADF stationarity tests, Chow tests (univariate and multivariate with ΔVIX and Δ(10Y–2Y) controls), Quandt Likelihood Ratio (QLR) tests for endogenous breakpoints, GARCH(1,1) with both Gaussian and skewed-t innovations, Principal Component Analysis (full-period, regime-split, and 60-day rolling), univariate and multivariate rolling OLS beta, ARIMA with Ljung-Box residual diagnostics, and bootstrap confidence intervals on correlation differences.

## Key findings

- The shock collapsed the market into a single factor: Shock-regime PC1 explains 82.8% of sector variance with near-uniform loadings, and mean pairwise correlation reached 0.807.
- The post-shock market is more multi-factor than pre-shock: PC1 fell from 50.3% to 42.0% of variance, mean pairwise correlation from 0.428 to 0.320, bootstrap 95% CI for the difference [+0.006, +0.209] excludes zero.
- Recovery was highly uneven: XLP recovered in 1 trading day, XLE in 190, with a 45-point total-return spread between the best and worst sector.
- Energy (XLE) decoupled from the market entirely, confirmed independently by QLR, PCA, rolling beta, GARCH conditional volatility, and drawdown-recovery analysis. The late-sample decoupling likely reflects Iran-Israel conflict and oil dynamics rather than the tariff itself.
- No new "tariff exposure" factor emerged in PC2 — the existing defensive-vs-growth factor structure absorbed the shock, with Pre-/Post-shock PC2 loading vectors correlated at 0.95.

## References

- **Aït-Sahalia, Y., and Xiu, D.** (2017). *Principal Component Analysis of High-Frequency Data.* Journal of the American Statistical Association.
- **Akhtaruzzaman, M. et al.** (2025). *DCC-GARCH analysis of tariff announcement effects on cross-market correlations.* Working paper / forthcoming journal article.
- **BIS Working Paper No. 1282** (2025). *Market whiplash after the 2025 tariff shock.* Bank for International Settlements.
- **Ferrara, L. et al.** (2025). *Firm-level reactions to trade policy risk: Evidence from the S&P 500.* Economics Letters.
- **Kaczmarek, T., Demir, E., Rouatbi, W., and Zaremba, A.** (2025). *Tariff exposure and sectoral vulnerability.* Research in International Business and Finance.
- **Yilmazkuday, H.** (2025). *U.S. tariffs and stock prices.* Finance Research Letters.

## Author

Vaibhav Wudaru — Georgia Tech, Quant Mentorship Final Project, April 2026
