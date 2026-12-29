# PetroVision AI — Global Oil Market Intelligence & Price Shock Prediction

An end-to-end, reproducible project using **actual daily Brent and WTI spot-price observations** from the U.S. Energy Information Administration (EIA), distributed through FRED.

> No synthetic oil prices or invented geopolitical events are included. The repository downloads source observations when you run the downloader. Data availability is subject to the source's latest published observation and revisions.

## What this project does

1. Downloads daily Brent (`DCOILBRENTEU`) and WTI (`DCOILWTICO`) spot prices.
2. Cleans and combines the series while preserving missing observations.
3. Engineers lagged returns, moving averages, rolling volatility and the Brent–WTI spread.
4. Detects statistically unusual daily moves using a trailing volatility threshold.
5. Trains a chronological next-trading-day direction classifier.
6. Stores observations and model outputs in MySQL.
7. Displays historical prices, spread, volatility and model evaluation in Streamlit.

## Data source and provenance

| Benchmark | FRED series | Original source | Frequency | Unit |
|---|---|---|---|---|
| Brent Europe spot | `DCOILBRENTEU` | EIA | Daily, business days | USD/barrel |
| WTI Cushing spot | `DCOILWTICO` | EIA | Daily, business days | USD/barrel |

FRED CSV endpoint:
- https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU
- https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO

Official references:
- EIA Open Data: https://www.eia.gov/opendata/
- FRED Brent: https://fred.stlouisfed.org/series/DCOILBRENTEU
- FRED WTI: https://fred.stlouisfed.org/series/DCOILWTICO

The FRED CSV endpoint is used for convenient reproducible downloads. For scheduled production pipelines, consider the official FRED API (API key required) or EIA API.

## Project structure

```text
PetroVision_AI/
├── data/
│   ├── raw/                 # downloaded source CSVs
│   └── processed/           # merged prices and engineered features
├── notebooks/
│   └── analysis_starter.ipynb
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
├── src/
│   ├── download_data.py
│   ├── prepare_features.py
│   ├── load_mysql.py
│   └── train_models.py
├── app.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Setup (Mac / Anaconda / MySQL Workbench)

### 1. Create an environment

```bash
conda create -n petrovision python=3.11 -y
conda activate petrovision
pip install -r requirements.txt
```

### 2. Download real source data

From the project root:

```bash
python src/download_data.py --start 2010-01-01
```

This writes:
- `data/raw/brent_daily.csv`
- `data/raw/wti_daily.csv`
- `data/processed/oil_prices.csv`

The downloader records the source series IDs and retrieval timestamp in `data/processed/data_manifest.json`.

### 3. Prepare analytical features

```bash
python src/prepare_features.py
```

Output: `data/processed/oil_features.csv`

### 4. Configure MySQL

Create a database in MySQL Workbench by running `sql/schema.sql`.

Copy `.env.example` to `.env` and enter your local MySQL connection values. Do not commit `.env` or passwords to GitHub.

Example:
```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=petrovision_ai
```

Load the data:

```bash
python src/load_mysql.py
```

### 5. Train the machine-learning model

```bash
python src/train_models.py
```

The script uses a chronological split (earlier dates for training, later dates for testing). It predicts the **direction of the next available trading-day return**, not a guaranteed future price. Results and predictions are saved under `data/processed/`.

### 6. Launch the dashboard

```bash
streamlit run app.py
```

## Methodology and limitations

- Daily spot prices are not the same as futures settlement prices.
- Brent and WTI have different physical delivery benchmarks; their spread is analytically meaningful but can change with logistics, quality and regional market conditions.
- Weekends and market holidays are not filled with fabricated prices.
- A next-trading-day target is formed by shifting the observed return series. The model does not assume calendar-day observations.
- Features use information available at the observation date. The split is chronological to reduce look-ahead bias.
- The shock flag is a statistical screening rule, not proof of a geopolitical cause.
- Oil markets are affected by many variables. This starter model is an educational research baseline, not trading advice.

## Next extensions (after the baseline works)

1. Add weekly U.S. crude inventories from EIA.
2. Add monthly OPEC production and IEA supply/demand indicators with their original release dates.
3. Add a documented event dataset with source URLs and event timestamps.
4. Build event studies with pre/post windows and comparison periods.
5. Add XGBoost and SHAP, then compare against the baseline without data leakage.
6. Add walk-forward validation and benchmark against a naïve model.

## Reproducibility checklist

- Keep raw source CSVs unchanged.
- Record retrieval date and source series IDs.
- Never replace missing source values with made-up prices.
- Save train/test date boundaries and model metrics.
- Cite the original EIA/FRED source in your report and GitHub README.
