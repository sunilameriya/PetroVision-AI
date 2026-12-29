import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"

SERIES = {
    "DCOILBRENTEU": "brent_usd_per_barrel",
    "DCOILWTICO": "wti_usd_per_barrel",
}

def download_series(series_id: str, start: str, end: str | None = None) -> pd.DataFrame:
    params = {"id": series_id, "cosd": start}
    if end:
        params["coed"] = end
    response = requests.get(FRED_CSV, params=params, timeout=60)
    response.raise_for_status()
    from io import StringIO
    frame = pd.read_csv(StringIO(response.text), na_values=".")
    date_col = "observation_date"
    if date_col not in frame.columns:
        raise ValueError(f"Unexpected FRED CSV format for {series_id}: {frame.columns.tolist()}")
    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    frame[series_id] = pd.to_numeric(frame[series_id], errors="coerce")
    frame = frame.dropna(subset=[date_col]).rename(
        columns={date_col: "date", series_id: SERIES[series_id]}
    )
    return frame.sort_values("date").reset_index(drop=True)

def main():
    parser = argparse.ArgumentParser(description="Download actual EIA-sourced Brent and WTI spot prices via FRED.")
    parser.add_argument("--start", default="2010-01-01")
    parser.add_argument("--end", default=None)
    args = parser.parse_args()

    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    frames = {}
    manifest = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "provider": "FRED CSV; underlying source: U.S. Energy Information Administration",
        "series": {},
        "start_requested": args.start,
        "end_requested": args.end or "latest available",
    }

    for series_id, filename in [("DCOILBRENTEU", "brent_daily.csv"), ("DCOILWTICO", "wti_daily.csv")]:
        df = download_series(series_id, args.start, args.end)
        df.to_csv(RAW / filename, index=False)
        frames[series_id] = df
        manifest["series"][series_id] = {
            "file": f"data/raw/{filename}",
            "rows": int(len(df)),
            "first_date": df["date"].min().date().isoformat() if len(df) else None,
            "last_date": df["date"].max().date().isoformat() if len(df) else None,
            "unit": "USD per barrel",
        }

    prices = frames["DCOILBRENTEU"].merge(frames["DCOILWTICO"], on="date", how="outer")
    prices = prices.sort_values("date").reset_index(drop=True)
    prices["brent_minus_wti_usd"] = prices["brent_usd_per_barrel"] - prices["wti_usd_per_barrel"]
    prices.to_csv(PROCESSED / "oil_prices.csv", index=False)
    (PROCESSED / "data_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(prices.tail(10).to_string(index=False))
    print(f"\nSaved {len(prices):,} dated rows to data/processed/oil_prices.csv")
    print("Missing values are preserved; no prices were fabricated.")

if __name__ == "__main__":
    main()
