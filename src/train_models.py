from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "oil_features.csv"
OUT = ROOT / "data" / "processed"

FEATURES = [
    "brent_return_1d", "brent_return_5d",
    "wti_return_1d", "wti_return_5d",
    "brent_volatility_20d", "wti_volatility_20d",
    "brent_minus_wti_usd",
]

def main():
    if not DATA.exists():
        raise FileNotFoundError("Run download_data.py and prepare_features.py first.")
    df = pd.read_csv(DATA, parse_dates=["date"]).sort_values("date")
    model_df = df.dropna(subset=["next_day_up"]).copy()
    model_df["next_day_up"] = model_df["next_day_up"].astype(int)

    # Strict chronological holdout: final 20% of observations are never used in fitting.
    split = int(len(model_df) * 0.80)
    train, test = model_df.iloc[:split], model_df.iloc[split:]
    if len(train) < 100 or len(test) < 30:
        raise ValueError("Not enough observations. Use a longer historical period.")

    X_train, y_train = train[FEATURES], train["next_day_up"]
    X_test, y_test = test[FEATURES], test["next_day_up"]

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(
            n_estimators=400, max_depth=6, min_samples_leaf=8,
            class_weight="balanced", random_state=42, n_jobs=-1
        )),
    ])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]

    metrics = {
        "train_start": train["date"].min().date().isoformat(),
        "train_end": train["date"].max().date().isoformat(),
        "test_start": test["date"].min().date().isoformat(),
        "test_end": test["date"].max().date().isoformat(),
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision": float(precision_score(y_test, pred, zero_division=0)),
        "recall": float(recall_score(y_test, pred, zero_division=0)),
        "f1": float(f1_score(y_test, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, prob)) if y_test.nunique() == 2 else None,
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),
        "classification_report": classification_report(y_test, pred, zero_division=0, output_dict=True),
        "features": FEATURES,
        "model": "RandomForestClassifier",
        "target": "direction of next observed trading-day Brent return",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, OUT / "next_day_direction_model.joblib")
    (OUT / "model_metrics.json").write_text(json.dumps(metrics, indent=2))

    results = test[["date", "brent_usd_per_barrel", "next_trading_day_brent_return", "next_day_up"]].copy()
    results["predicted_next_day_up"] = pred
    results["probability_up"] = prob
    results.to_csv(OUT / "test_predictions.csv", index=False)

    print(json.dumps({k: v for k, v in metrics.items() if k != "classification_report"}, indent=2))
    print("\nBaseline comparison: also compare against always predicting the majority class.")
    print("Important: a high score is not guaranteed; report the measured holdout performance.")

if __name__ == "__main__":
    main()
