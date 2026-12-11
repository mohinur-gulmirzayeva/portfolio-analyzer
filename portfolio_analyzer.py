"""Portfolio Analyzer.

Reads daily prices from a CSV file and calculates basic risk and return
metrics for each asset and for a weighted portfolio:

* annualized return
* annualized volatility
* Sharpe ratio
* maximum drawdown
* correlation between assets

Charts and a metrics table are saved to the output folder.

Example:
    python portfolio_analyzer.py --data sample_prices.csv
    python portfolio_analyzer.py --data sample_prices.csv \
        --weights "BANK_A=0.4,TECH_B=0.3,ENERGY_C=0.2,BONDS_D=0.1" --rf 0.05
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw charts to files, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TRADING_DAYS = 252  # approximate number of trading days in a year


def load_prices(path):
    """Load prices from a CSV file with a 'Date' column and one column per asset."""
    prices = pd.read_csv(path, index_col="Date", parse_dates=True).sort_index()
    prices = prices.dropna(how="all").ffill().dropna()
    if prices.shape[0] < 2:
        raise ValueError("Need at least two rows of prices.")
    return prices


def calculate_returns(prices):
    """Daily percentage returns: today's price / yesterday's price - 1."""
    return prices.pct_change().dropna()


def parse_weights(text, tickers):
    """Turn 'A=0.5,B=0.5' into a Series of weights. No text means equal weights."""
    if not text:
        return pd.Series(1 / len(tickers), index=tickers)

    weights = {}
    for item in text.split(","):
        name, value = item.split("=")
        weights[name.strip()] = float(value)

    unknown = set(weights) - set(tickers)
    if unknown:
        raise ValueError(f"Unknown tickers in weights: {sorted(unknown)}")

    series = pd.Series(weights).reindex(tickers).fillna(0.0)
    if not np.isclose(series.sum(), 1.0):
        raise ValueError(f"Weights must sum to 1, got {series.sum():.4f}")
    return series


def annualized_return(returns):
    """Geometric average yearly return."""
    total_growth = (1 + returns).prod()
    years = len(returns) / TRADING_DAYS
    return total_growth ** (1 / years) - 1


def annualized_volatility(returns):
    """Standard deviation of daily returns scaled to one year."""
    return returns.std() * np.sqrt(TRADING_DAYS)


def sharpe_ratio(returns, risk_free_rate=0.0):
    """Extra return earned per unit of risk (risk-free rate is annual)."""
    return (annualized_return(returns) - risk_free_rate) / annualized_volatility(returns)


def drawdown_series(returns):
    """How far the value is below its previous peak, day by day."""
    wealth = (1 + returns).cumprod()
    return wealth / wealth.cummax() - 1


def summarize(returns, risk_free_rate=0.0):
    """Metrics table: one row per asset (and the portfolio)."""
    return pd.DataFrame(
        {
            "Annual return": annualized_return(returns),
            "Annual volatility": annualized_volatility(returns),
            "Sharpe ratio": sharpe_ratio(returns, risk_free_rate),
            "Max drawdown": drawdown_series(returns).min(),
        }
    )


def plot_growth(returns, output_dir):
    """Growth of 1 unit invested at the start."""
    growth = (1 + returns).cumprod()
    ax = growth.plot(figsize=(10, 5))
    ax.set_title("Growth of 1 unit invested")
    ax.set_ylabel("Value")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "growth.png", dpi=150)
    plt.close()


def plot_drawdown(portfolio_returns, output_dir):
    """Portfolio drawdown over time."""
    drawdown = drawdown_series(portfolio_returns)
    ax = drawdown.plot(figsize=(10, 4), color="crimson")
    ax.fill_between(drawdown.index, drawdown.values, 0, color="crimson", alpha=0.2)
    ax.set_title("Portfolio drawdown")
    ax.set_ylabel("Below previous peak")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "drawdown.png", dpi=150)
    plt.close()


def plot_correlation(returns, output_dir):
    """Correlation heatmap between assets."""
    corr = returns.corr()
    fig, ax = plt.subplots(figsize=(6, 5))
    image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center")
    fig.colorbar(image)
    ax.set_title("Correlation of daily returns")
    plt.tight_layout()
    plt.savefig(output_dir / "correlation.png", dpi=150)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Portfolio risk and return analyzer")
    parser.add_argument("--data", default="sample_prices.csv", help="CSV with prices")
    parser.add_argument("--weights", default=None, help='e.g. "A=0.6,B=0.4"')
    parser.add_argument("--rf", type=float, default=0.0, help="annual risk-free rate, e.g. 0.05")
    parser.add_argument("--out", default="output", help="folder for results")
    args = parser.parse_args()

    output_dir = Path(args.out)
    output_dir.mkdir(exist_ok=True)

    prices = load_prices(args.data)
    returns = calculate_returns(prices)
    weights = parse_weights(args.weights, list(prices.columns))

    # Daily portfolio return = weighted sum of asset returns (daily rebalancing).
    returns["PORTFOLIO"] = returns[weights.index].mul(weights).sum(axis=1)

    metrics = summarize(returns, args.rf)
    metrics.to_csv(output_dir / "metrics.csv")

    plot_growth(returns, output_dir)
    plot_drawdown(returns["PORTFOLIO"], output_dir)
    plot_correlation(returns.drop(columns="PORTFOLIO"), output_dir)

    print(f"Period: {prices.index[0].date()} to {prices.index[-1].date()}")
    print("Weights:", ", ".join(f"{k}={v:.2f}" for k, v in weights.items()))
    print()
    print(metrics.to_string(float_format=lambda x: f"{x:.3f}"))
    print(f"\nCharts and metrics.csv saved to: {output_dir}/")


if __name__ == "__main__":
    main()
