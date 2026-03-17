import argparse
import json
import os
from dataclasses import dataclass

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from data_generator import generate_synthetic_data


@dataclass
class Config:
    n_samples: int = 1500
    random_seed: int = 42
    output_csv: str = os.path.join("data", "synthetic_reports.csv")
    model_json: str = os.path.join("model", "reward_model.json")
    metrics_json: str = os.path.join("model", "metrics.json")


def normalize_distance(df: pd.DataFrame) -> pd.DataFrame:
    min_d = df["Distance_km"].min()
    max_d = df["Distance_km"].max()
    df = df.copy()
    df["Distance_scaled"] = (df["Distance_km"] - min_d) / (max_d - min_d)
    return df, float(min_d), float(max_d)


def train_model(df: pd.DataFrame, min_d: float, max_d: float, cfg: Config) -> None:
    feature_cols = ["TargetType", "ActionType", "Distance_scaled", "OperationTime"]
    X = df[feature_cols]
    y = df["RewardScore"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=cfg.random_seed
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)

    model_payload = {
        "model_type": "LinearRegression",
        "feature_names": feature_cols,
        "coefficients": model.coef_.round(6).tolist(),
        "intercept": round(float(model.intercept_), 6),
        "distance_scaler": {
            "min": round(min_d, 6),
            "max": round(max_d, 6),
        },
    }

    metrics_payload = {
        "mae": round(float(mae), 6),
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
    }

    with open(cfg.model_json, "w", encoding="utf-8") as f:
        json.dump(model_payload, f, ensure_ascii=False, indent=2)

    with open(cfg.metrics_json, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, ensure_ascii=False, indent=2)


def main() -> None:
    cfg = Config()

    parser = argparse.ArgumentParser(
        description="Train reward model on synthetic or provided CSV data."
    )
    parser.add_argument(
        "-d",
        "--data",
        default=None,
        help="Path to CSV file with training data. If omitted, synthetic data is generated.",
    )
    parser.add_argument("--n-samples", type=int, default=cfg.n_samples)
    parser.add_argument("--seed", type=int, default=cfg.random_seed)
    args = parser.parse_args()

    if args.data:
        df = pd.read_csv(args.data)
    else:
        df = generate_synthetic_data(args.n_samples, args.seed)

    required = {"TargetType", "ActionType", "Distance_km", "OperationTime", "RewardScore"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in dataset: {sorted(missing)}")

    df, min_d, max_d = normalize_distance(df)

    os.makedirs(os.path.dirname(cfg.output_csv), exist_ok=True)
    os.makedirs(os.path.dirname(cfg.model_json), exist_ok=True)

    if not args.data:
        df.to_csv(cfg.output_csv, index=False)

    train_model(df, min_d, max_d, cfg)

    if not args.data:
        print(f"Saved dataset: {cfg.output_csv}")
    print(f"Saved model:   {cfg.model_json}")
    print(f"Saved metrics: {cfg.metrics_json}")


if __name__ == "__main__":
    main()
