from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "oil_prices.csv"
OUTPUT = ROOT / "data" / "processed" / "oil_features.csv"

def main():
    if not INPUT.exists():
        raise FileNotFoundError("Run python src/download_data.py first.")
    df = pd.read_csv(INPUT, parse_dates=["date"]).sort_values("date").reset_index(drop=True)

    for col, prefix in [
        ("brent_usd_per_barrel", "brent"),
        ("wti_usd_per_barrel", "wti"),
    ]:
        df[f"{prefix}_return_1d"] = df[col].pct_change()
        df[f"{prefix}_return_5d"] = df[col].pct_change(5)
        df[f"{prefix}_ma_5"] = df[col].rolling(5, min_periods=5).mean()
        df[f"{prefix}_ma_20"] = df[col].rolling(20, min_periods=20).mean()
        df[f"{prefix}_volatility_20d"] = df[f"{prefix}_return_1d"].rolling(20, min_periods=20).std()

    # Rolling shock threshold uses trailing observations only (shift(1)).
    brent_ret = df["brent_return_1d"]
    trailing_mean = brent_ret.rolling(60, min_periods=40).mean().shift(1)
    trailing_std = brent_ret.rolling(60, min_periods=40).std().shift(1)
    df["brent_shock_threshold"] = trailing_mean.abs() + 2 * trailing_std
    df["brent_price_shock"] = (
        brent_ret.abs() > df["brent_shock_threshold"]
    ).astype("Int64")

    # Target: direction of the next observed trading-day Brent return.
    df["next_trading_day_brent_return"] = brent_ret.shift(-1)
    df["next_day_up"] = (df["next_trading_day_brent_return"] > 0).astype("Int64")
    df.loc[df["next_trading_day_brent_return"].isna(), "next_day_up"] = pd.NA

    df.to_csv(OUTPUT, index=False)
    print(df.tail(10).to_string(index=False))
    print(f"\nSaved features to {OUTPUT}")

if __name__ == "__main__":
    main()
