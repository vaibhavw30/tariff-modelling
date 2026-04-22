"""
Central configuration for the tariff shock analysis project.
All constants, tickers, dates, regime boundaries, and visual styling live here.
END_DATE is computed at import time from today's date.
"""

import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# TICKERS
# ============================================================

SECTOR_TICKERS = {
    'XLK': 'Technology',
    'XLF': 'Financials',
    'XLI': 'Industrials',
    'XLE': 'Energy',
    'XLP': 'Consumer Staples',
    'XLY': 'Consumer Discretionary',
    'XLV': 'Healthcare',
    'XLB': 'Materials',
    'XLC': 'Communication Services',
    'XLU': 'Utilities',
    'XLRE': 'Real Estate',
}

BENCHMARK = 'SPY'
ALL_TICKERS = list(SECTOR_TICKERS.keys()) + [BENCHMARK]

# ============================================================
# TRADE EXPOSURE CLASSIFICATION
# ============================================================
# Based on GICS sector supply chain exposure to international trade.
# Trade-exposed: sectors with significant import/export dependencies
# or direct tariff impact on input costs and revenue.

TRADE_EXPOSED = ['XLI', 'XLY', 'XLE', 'XLB']
DEFENSIVE = ['XLV', 'XLP', 'XLU']
MIXED = ['XLK', 'XLF', 'XLC', 'XLRE']

# ============================================================
# DATE RANGES
# ============================================================

START_DATE = '2025-01-02'
# yfinance treats `end` as exclusive, so add 1 day so the latest available
# trading-day close is included. This also makes the notebook reproducible
# across days: every run refreshes to the current date automatically.
END_DATE = (pd.Timestamp.today().normalize() + pd.Timedelta(days=1)).strftime('%Y-%m-%d')

# ============================================================
# KEY EVENT DATES
# ============================================================

TARIFF_ANNOUNCEMENT = pd.Timestamp('2025-04-02')
TARIFF_PAUSE = pd.Timestamp('2025-04-09')        # 90-day pause for non-retaliating countries
TARIFF_IMPLEMENTATION = pd.Timestamp('2025-08-07') # Actual enforcement of differentiated duties

# Standard event list for vertical lines on plots
EVENTS = [
    (TARIFF_ANNOUNCEMENT, 'Liberation Day', '#D32F2F'),
    (TARIFF_PAUSE, '90-Day Pause', '#388E3C'),
]

# ============================================================
# REGIME BOUNDARIES
# ============================================================
# Pre-Shock:  Baseline period before any tariff action
# Shock:      Announcement through initial recovery / 90-day pause window
# Post-Shock: New equilibrium period (has it reverted or not?)

REGIME_DATES = {
    'Pre-Shock': (pd.Timestamp('2025-01-02'), pd.Timestamp('2025-04-01')),
    'Shock': (pd.Timestamp('2025-04-02'), pd.Timestamp('2025-05-30')),
    'Post-Shock': (pd.Timestamp('2025-06-02'), pd.Timestamp(END_DATE)),
}

REGIME_ORDER = ['Pre-Shock', 'Shock', 'Post-Shock']

# ============================================================
# ROLLING WINDOW SIZES (in trading days)
# ============================================================

VOL_WINDOW = 30       # Rolling volatility
CORR_WINDOW = 60      # Rolling pairwise correlations
BETA_WINDOW = 60      # Rolling OLS beta
PCA_WINDOW = 60       # Rolling PCA

# ============================================================
# FRED SERIES
# ============================================================

FRED_SERIES = {
    'VIX': 'VIXCLS',
    '10Y_Yield': 'DGS10',
    '2Y_Yield': 'DGS2',
    'Fed_Funds': 'FEDFUNDS',
    '10Y_2Y_Spread': 'T10Y2Y',
}

# ============================================================
# DATA PATHS
# ============================================================

# Paths are anchored to the project root (parent of src/) so they resolve
# identically whether the notebook is launched from the repo root or from
# notebooks/. Reviewers with a fresh clone will hit the committed CSVs.
import os as _os
_PROJ_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(__file__), '..'))

RAW_DATA_DIR = _os.path.join(_PROJ_ROOT, 'data', 'raw')
PROCESSED_DATA_DIR = _os.path.join(_PROJ_ROOT, 'data', 'processed')
ETF_CACHE_PATH = _os.path.join(RAW_DATA_DIR, 'etf_prices.csv')
FRED_CACHE_PATH = _os.path.join(RAW_DATA_DIR, 'fred_macro.csv')
CLEAN_PRICES_PATH = _os.path.join(PROCESSED_DATA_DIR, 'clean_prices.csv')
CLEAN_RETURNS_PATH = _os.path.join(PROCESSED_DATA_DIR, 'log_returns.csv')
CLEAN_MACRO_PATH = _os.path.join(PROCESSED_DATA_DIR, 'macro_aligned.csv')

# ============================================================
# VISUALIZATION STYLE
# ============================================================

def setup_plot_style():
    """Configure matplotlib/seaborn defaults for the entire notebook."""
    plt.style.use('seaborn-v0_8-whitegrid')
    plt.rcParams.update({
        'figure.figsize': (14, 7),
        'font.size': 11,
        'axes.titlesize': 14,
        'axes.labelsize': 12,
        'legend.fontsize': 10,
        'figure.dpi': 100,
        'savefig.dpi': 150,
        'axes.spines.top': False,
        'axes.spines.right': False,
    })

# Color palette: warm = trade-exposed, cool = defensive, neutral = mixed
SECTOR_COLORS = {
    'XLI': '#D32F2F',   # red
    'XLY': '#F57C00',   # orange
    'XLE': '#E64A19',   # deep orange
    'XLB': '#FF7043',   # salmon
    'XLV': '#1976D2',   # blue
    'XLP': '#0288D1',   # light blue
    'XLU': '#00838F',   # teal
    'XLK': '#7B1FA2',   # purple
    'XLF': '#455A64',   # blue-grey
    'XLC': '#6A1B9A',   # deep purple
    'XLRE': '#78909C',  # grey
    'SPY': '#212121',   # near-black
}

REGIME_COLORS = {
    'Pre-Shock': '#90CAF9',   # light blue
    'Shock': '#EF5350',       # red
    'Post-Shock': '#A5D6A7',  # light green
}

# Pairs for rolling correlation plots (chosen for analytical interest)
CORRELATION_PAIRS = [
    ('XLI', 'XLK'),   # trade-exposed vs tech
    ('XLP', 'XLY'),   # defensive vs discretionary
    ('XLE', 'XLF'),   # energy vs financials
    ('XLI', 'XLV'),   # industrials vs healthcare
]

# Sectors to highlight in ARIMA modeling (one from each group)
ARIMA_SECTORS = ['XLI', 'XLV', 'XLK']
ARIMA_TRAIN_END = '2025-05-30'
