from pathlib import Path
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def main():
    required = ["MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        raise RuntimeError(f"Missing settings in .env: {', '.join(missing)}")

    url = (
        f"mysql+pymysql://{os.environ['MYSQL_USER']}:{os.environ['MYSQL_PASSWORD']}"
        f"@{os.environ['MYSQL_HOST']}:{os.environ['MYSQL_PORT']}/{os.environ['MYSQL_DATABASE']}"
    )
    engine = create_engine(url, pool_pre_ping=True)

    prices_path = ROOT / "data" / "processed" / "oil_prices.csv"
    features_path = ROOT / "data" / "processed" / "oil_features.csv"
    if not prices_path.exists() or not features_path.exists():
        raise FileNotFoundError("Download and prepare the data before loading MySQL.")

    prices = pd.read_csv(prices_path, parse_dates=["date"])
    features = pd.read_csv(features_path, parse_dates=["date"])

    with engine.begin() as conn:
        conn.execute(text("DELETE FROM oil_prices"))
        conn.execute(text("DELETE FROM oil_market_features"))

    prices.to_sql("oil_prices", engine, if_exists="append", index=False, chunksize=1000)
    features.to_sql("oil_market_features", engine, if_exists="append", index=False, chunksize=1000)
    print(f"Loaded {len(prices):,} price rows and {len(features):,} feature rows into MySQL.")

if __name__ == "__main__":
    main()
