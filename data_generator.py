import argparse
import os

import numpy as np
import pandas as pd


def generate_synthetic_data(n_samples: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    target_type = rng.integers(0, 5, size=n_samples)  # 0..4
    action_type = rng.integers(0, 2, size=n_samples)  # 0 destroy, 1 capture
    distance_km = rng.uniform(0.1, 50.0, size=n_samples).round(2)
    operation_time = rng.integers(0, 2, size=n_samples)  # 0 day, 1 night

    # Base reward by target type
    target_weights = np.array([8, 12, 18, 24, 30], dtype=float)
    base = target_weights[target_type]

    # Capture is more valuable than destroy
    action_multiplier = np.where(action_type == 1, 1.35, 1.0)

    # Night bonus
    night_bonus = np.where(operation_time == 1, 3.0, 0.0)

    # Longer distance slightly increases complexity
    distance_bonus = distance_km * 0.08

    # Add mild noise to keep it realistic
    noise = rng.normal(0.0, 1.2, size=n_samples)

    reward_score = base * action_multiplier + night_bonus + distance_bonus + noise
    reward_score = np.maximum(reward_score, 0.0)

    df = pd.DataFrame(
        {
            "TargetType": target_type,
            "ActionType": action_type,
            "Distance_km": distance_km,
            "OperationTime": operation_time,
            "RewardScore": reward_score.round(2),
        }
    )

    return df


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate synthetic combat report data to CSV."
    )
    parser.add_argument("-n", "--n-samples", type=int, default=1500)
    parser.add_argument("-s", "--seed", type=int, default=42)
    parser.add_argument(
        "-o",
        "--output",
        default=os.path.join("data", "synthetic_reports.csv"),
    )
    args = parser.parse_args()

    df = generate_synthetic_data(args.n_samples, args.seed)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    df.to_csv(args.output, index=False)

    print(f"Saved dataset: {args.output}")
    print(f"Rows: {len(df)}")


if __name__ == "__main__":
    main()
