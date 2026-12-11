"""Creates sample_prices.csv with SYNTHETIC (made-up) daily prices.

The data is random and only meant for testing the analyzer.
Replace sample_prices.csv with real prices for real analysis.
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(11)  # fixed seed: same data every run
dates = pd.bdate_range("2023-01-02", "2025-12-31")

# name: (expected yearly return, yearly volatility)
assets = {
    "BANK_A": (0.12, 0.22),
    "TECH_B": (0.18, 0.35),
    "ENERGY_C": (0.08, 0.28),
    "BONDS_D": (0.05, 0.06),
}

market = rng.normal(0, 1, len(dates))  # common factor makes assets correlated
prices = {}
for name, (mu, sigma) in assets.items():
    own = rng.normal(0, 1, len(dates))
    shock = 0.5 * market + np.sqrt(1 - 0.5**2) * own
    daily = mu / 252 + sigma / np.sqrt(252) * shock
    prices[name] = 100 * np.cumprod(1 + daily)

df = pd.DataFrame(prices, index=dates).round(2)
df.index.name = "Date"
df.to_csv("sample_prices.csv")
print(f"Saved sample_prices.csv with {len(df)} rows")
