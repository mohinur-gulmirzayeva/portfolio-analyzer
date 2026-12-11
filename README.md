# Portfolio Analyzer

A small Python tool that measures the risk and return of a portfolio from daily price data. It is a learning project from my Finance and Financial Technologies studies.

![Growth of 1 unit invested](growth_example.png)

## What it does

Reads a CSV with daily prices and calculates, for every asset and for a weighted portfolio:

- **Annualized return**: geometric average yearly growth
- **Annualized volatility**: standard deviation of daily returns scaled to one year
- **Sharpe ratio**: return above the risk-free rate per unit of risk
- **Maximum drawdown**: the largest fall from a previous peak
- **Correlation** between assets (heatmap)

Results are saved as `metrics.csv` and three charts (growth, drawdown, correlation).

## Quick start

```bash
pip install -r requirements.txt
python generate_sample_data.py          # creates sample_prices.csv (synthetic data)
python portfolio_analyzer.py --data sample_prices.csv \
    --weights "BANK_A=0.4,TECH_B=0.3,ENERGY_C=0.2,BONDS_D=0.1" --rf 0.05
```

Options:

| Option | Meaning | Default |
| --- | --- | --- |
| `--data` | CSV file with prices | `sample_prices.csv` |
| `--weights` | Portfolio weights, must sum to 1 | equal weights |
| `--rf` | Annual risk-free rate, e.g. `0.05` for 5% | `0.0` |
| `--out` | Folder for charts and metrics | `output` |

## Example output (synthetic data)

```
           Annual return  Annual volatility  Sharpe ratio  Max drawdown
BANK_A             0.130              0.215         0.371        -0.260
TECH_B             0.243              0.358         0.539        -0.327
ENERGY_C           0.278              0.285         0.801        -0.267
BONDS_D            0.047              0.059        -0.043        -0.058
PORTFOLIO          0.208              0.178         0.884        -0.162
```

The portfolio has lower volatility than most single assets because the assets are not perfectly correlated. That is the idea of diversification.

## Using real data

The CSV must have a `Date` column and one column of prices per asset:

```
Date,AAPL,MSFT,SPY
2024-01-02,185.64,370.87,472.65
```

Historical prices can be exported as CSV from sources such as Yahoo Finance. Put the file in the project folder and pass it with `--data`.

## Important notes

- `sample_prices.csv` is **synthetic (randomly generated)** and exists only to test the code. The results say nothing about real markets.
- The portfolio return assumes daily rebalancing to the chosen weights, and transaction costs are ignored.
- This project is for learning purposes and is not investment advice.

## Ideas for next steps

- Download prices automatically with the `yfinance` library
- Add Value at Risk (VaR)
- Find the minimum-variance portfolio
- Compare the portfolio with a benchmark index

## Tech

Python 3, pandas, NumPy, Matplotlib.
