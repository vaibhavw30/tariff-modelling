"""
Shared utility functions for plotting, regime labeling, and feature engineering.
These are imported by the notebook to keep analysis cells concise.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


def label_regimes(index, regime_dates):
    """
    Assign a regime label to each date in the index.

    Parameters:
        index: pd.DatetimeIndex
        regime_dates: dict of {regime_name: (start_timestamp, end_timestamp)}

    Returns:
        pd.Series of regime labels
    """
    labels = pd.Series('Unclassified', index=index, name='Regime')
    for regime_name, (start, end) in regime_dates.items():
        mask = (index >= start) & (index <= end)
        labels[mask] = regime_name
    return labels


def compute_rolling_volatility(log_returns, window, annualize=True):
    """Annualized rolling standard deviation of log returns."""
    vol = log_returns.rolling(window).std()
    if annualize:
        vol = vol * np.sqrt(252)
    return vol


def compute_drawdown(prices):
    """Drawdown from running cumulative max for each column."""
    cummax = prices.cummax()
    return (prices - cummax) / cummax


def compute_cumulative_returns(simple_returns):
    """Cumulative return series (starts at 1.0)."""
    return (1 + simple_returns).cumprod()


def compute_normalized_prices(prices, base_date):
    """
    Rebase all price series to 100 on the trading day closest to base_date.

    Returns:
        (normalized_df, actual_base_date)
    """
    idx = prices.index.get_indexer([base_date], method='ffill')[0]
    base_idx = prices.index[idx]
    base_prices = prices.loc[base_idx]
    normalized = (prices / base_prices) * 100
    return normalized, base_idx


def add_event_lines(ax, events, ypos='top'):
    """
    Add vertical dashed lines for key events to a matplotlib axes.

    Parameters:
        ax: matplotlib Axes
        events: list of (pd.Timestamp, label_str, color_str)
        ypos: 'top' or 'bottom' for label placement
    """
    for date, label, color in events:
        ax.axvline(date, color=color, linestyle='--', alpha=0.6, linewidth=1.5)
        ylim = ax.get_ylim()
        y = ylim[1] * 0.97 if ypos == 'top' else ylim[0] + (ylim[1] - ylim[0]) * 0.03
        ax.text(date + pd.Timedelta(days=1), y, label,
                rotation=90, va='top' if ypos == 'top' else 'bottom',
                fontsize=8, color=color, alpha=0.8)


def format_date_axis(ax):
    """Apply consistent date formatting to x-axis."""
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')


def descriptive_stats_table(log_returns, sector_tickers):
    """
    Compute annualized descriptive statistics for all sectors.

    Returns:
        pd.DataFrame with mean, vol, sharpe, min, max, skew, kurtosis
    """
    sectors = list(sector_tickers.keys())
    stats = pd.DataFrame({
        'Sector': [sector_tickers[t] for t in sectors],
        'Ann. Return (%)': (log_returns[sectors].mean() * 252 * 100).values,
        'Ann. Vol (%)': (log_returns[sectors].std() * np.sqrt(252) * 100).values,
        'Sharpe': ((log_returns[sectors].mean() * 252) /
                   (log_returns[sectors].std() * np.sqrt(252))).values,
        'Daily Min (%)': (log_returns[sectors].min() * 100).values,
        'Daily Max (%)': (log_returns[sectors].max() * 100).values,
        'Skewness': log_returns[sectors].skew().values,
        'Kurtosis': log_returns[sectors].kurtosis().values,
    }, index=sectors)
    return stats.round(3)
