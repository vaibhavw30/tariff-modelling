"""
Data download, caching, cleaning, and validation.

Design decisions:
- All downloads are cached to CSV on first run. Subsequent runs load from cache.
- To force a fresh download, delete the CSV files in data/raw/.
- Forward-fill only (no interpolation) — standard for financial time series.
- FRED data is aligned to ETF trading dates via inner join + forward-fill.
"""

import os
import pandas as pd
import numpy as np
import yfinance as yf
from dotenv import load_dotenv

# Load .env from project root (handles both notebook and script execution)
load_dotenv()
# Also try parent directory in case we're running from notebooks/
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))


def _get_fred_key():
    """Retrieve FRED API key from environment."""
    key = os.getenv('FRED_API_KEY')
    if not key or key == 'your_key_here':
        raise ValueError(
            "FRED API key not found. Copy .env.example to .env and paste your key.\n"
            "Get a free key at: https://fred.stlouisfed.org/docs/api/api_key.html"
        )
    return key


def download_etf_data(tickers, start, end, cache_path):
    """
    Download daily adjusted close prices from Yahoo Finance.
    Caches to CSV after first download.

    Parameters:
        tickers: list of ticker strings
        start: start date string (YYYY-MM-DD)
        end: end date string (YYYY-MM-DD)
        cache_path: path to CSV cache file

    Returns:
        pd.DataFrame with DatetimeIndex and one column per ticker
    """
    # Check cache
    if os.path.exists(cache_path):
        cached = pd.read_csv(cache_path, index_col=0, parse_dates=True)
        # Verify all tickers present
        missing = [t for t in tickers if t not in cached.columns]
        if not missing:
            print(f"[ETF] Loaded {len(cached)} days from cache: {cache_path}")
            return cached
        else:
            print(f"[ETF] Cache missing tickers {missing}, re-downloading...")

    # Download
    print(f"[ETF] Downloading {len(tickers)} tickers from Yahoo Finance...")
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=True)

    # yf.download returns MultiIndex columns: (field, ticker)
    # Extract Close prices
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw['Close']
    else:
        # Single ticker case
        prices = raw[['Close']].rename(columns={'Close': tickers[0]})

    # Ensure directory exists
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    prices.to_csv(cache_path)
    print(f"[ETF] Downloaded {len(prices)} trading days → {cache_path}")
    return prices


def download_fred_data(series_dict, start, cache_path):
    """
    Download macro series from FRED API.
    Caches to CSV after first download.

    Parameters:
        series_dict: dict of {friendly_name: FRED_series_id}
        start: start date string
        cache_path: path to CSV cache file

    Returns:
        pd.DataFrame with DatetimeIndex and one column per series
    """
    # Check cache
    if os.path.exists(cache_path):
        cached = pd.read_csv(cache_path, index_col=0, parse_dates=True)
        print(f"[FRED] Loaded {len(cached)} observations from cache: {cache_path}")
        return cached

    # Download
    from fredapi import Fred
    api_key = _get_fred_key()
    fred = Fred(api_key=api_key)

    frames = {}
    for name, series_id in series_dict.items():
        try:
            s = fred.get_series(series_id, observation_start=start)
            frames[name] = s
            print(f"[FRED] {name} ({series_id}): {len(s)} observations")
        except Exception as e:
            print(f"[FRED] WARNING — failed to download {name} ({series_id}): {e}")

    if not frames:
        print("[FRED] No series downloaded. Returning empty DataFrame.")
        return pd.DataFrame()

    macro = pd.DataFrame(frames)
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    macro.to_csv(cache_path)
    print(f"[FRED] Saved {len(macro)} observations → {cache_path}")
    return macro


def clean_and_validate(prices, macro):
    """
    Clean ETF prices and FRED macro data, align dates, validate.

    Cleaning steps:
    1. Forward-fill missing ETF values (market holidays, half-days)
    2. Drop leading NaN rows (before first valid trading day)
    3. Align FRED data to ETF trading calendar via reindex + forward-fill
    4. Assert no remaining NaN, no duplicate dates, sufficient length

    Returns:
        (prices_clean, macro_aligned) — both as pd.DataFrames
    """
    print("\n--- Data Cleaning ---")

    # --- ETF ---
    etf_fills = prices.isnull().sum()
    if etf_fills.sum() > 0:
        print(f"  Forward-filling {etf_fills.sum()} missing ETF values:")
        for col in etf_fills[etf_fills > 0].index:
            print(f"    {col}: {etf_fills[col]} gaps")
    prices = prices.ffill().dropna()

    # --- FRED ---
    if not macro.empty:
        macro = macro.reindex(prices.index).ffill()
        fred_fills = macro.isnull().sum()
        if fred_fills.sum() > 0:
            print(f"  Forward-filled {fred_fills.sum()} FRED values after date alignment")
        # Drop any remaining NaN at start (FRED series may start later)
        macro = macro.bfill().ffill()
    else:
        print("  No FRED data to align — macro overlay will be skipped")
        macro = pd.DataFrame(index=prices.index)

    # --- Validation ---
    print("\n--- Validation ---")
    assert prices.index.duplicated().sum() == 0, "FAIL: Duplicate dates in ETF data"
    print(f"  ✓ No duplicate dates")

    assert prices.isnull().sum().sum() == 0, "FAIL: NaN values remain in ETF data"
    print(f"  ✓ No NaN values in ETF data")

    assert len(prices) >= 200, f"FAIL: Only {len(prices)} trading days (need ≥200)"
    print(f"  ✓ Sufficient data: {len(prices)} trading days")

    date_range = f"{prices.index[0].strftime('%Y-%m-%d')} → {prices.index[-1].strftime('%Y-%m-%d')}"
    print(f"  ✓ Date range: {date_range}")
    print(f"  ✓ ETF shape: {prices.shape}")
    print(f"  ✓ FRED shape: {macro.shape}")

    return prices, macro


def compute_returns(prices):
    """
    Compute log and simple returns from price data.

    Log returns: used for all statistical modeling (additive, ~normal).
    Simple returns: used for cumulative return charts (compounds correctly).

    Returns:
        (log_returns, simple_returns) — both pd.DataFrames, first row dropped
    """
    log_ret = np.log(prices / prices.shift(1)).iloc[1:]  # drop first NaN row
    simple_ret = prices.pct_change().iloc[1:]
    return log_ret, simple_ret


def load_or_build_all(config):
    """
    Master function: load cached processed data or build from scratch.

    Parameters:
        config: module with all path/ticker/date constants (src.config)

    Returns:
        dict with keys: prices, macro, log_returns, simple_returns
    """
    # Check for processed data first
    if (os.path.exists(config.CLEAN_PRICES_PATH) and
        os.path.exists(config.CLEAN_RETURNS_PATH)):
        print("Loading processed data from cache...")
        prices = pd.read_csv(config.CLEAN_PRICES_PATH, index_col=0, parse_dates=True)
        log_returns = pd.read_csv(config.CLEAN_RETURNS_PATH, index_col=0, parse_dates=True)
        simple_returns = prices.pct_change().iloc[1:]

        macro = pd.DataFrame(index=prices.index)
        if os.path.exists(config.CLEAN_MACRO_PATH):
            macro = pd.read_csv(config.CLEAN_MACRO_PATH, index_col=0, parse_dates=True)

        return {
            'prices': prices,
            'macro': macro,
            'log_returns': log_returns,
            'simple_returns': simple_returns,
        }

    # Build from raw downloads
    prices = download_etf_data(
        config.ALL_TICKERS, config.START_DATE, config.END_DATE, config.ETF_CACHE_PATH
    )
    macro = download_fred_data(
        config.FRED_SERIES, config.START_DATE, config.FRED_CACHE_PATH
    )

    prices, macro = clean_and_validate(prices, macro)
    log_returns, simple_returns = compute_returns(prices)

    # Cache processed data
    os.makedirs(config.PROCESSED_DATA_DIR, exist_ok=True)
    prices.to_csv(config.CLEAN_PRICES_PATH)
    log_returns.to_csv(config.CLEAN_RETURNS_PATH)
    if not macro.empty:
        macro.to_csv(config.CLEAN_MACRO_PATH)

    print(f"\nProcessed data cached to {config.PROCESSED_DATA_DIR}/")

    return {
        'prices': prices,
        'macro': macro,
        'log_returns': log_returns,
        'simple_returns': simple_returns,
    }
