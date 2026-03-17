import argparse
import json
import os

import numpy as np


def generate_report(n_crews: int, min_missions: int, max_missions: int, seed: int = 42):
    rng = np.random.default_rng(seed)
    crews = []

    for idx in range(n_crews):
        crew_id = f"CREW-{idx + 1:03d}"
        n_missions = int(rng.integers(min_missions, max_missions + 1))
        missions = []
        for _ in range(n_missions):
            missions.append(
                {
                    "target_type": int(rng.integers(0, 5)),
                    "action_type": int(rng.integers(0, 2)),
                    "distance_km": round(float(rng.uniform(0.1, 50.0)), 2),
                    "operation_time": int(rng.integers(0, 2)),
                }
            )
        crews.append({"crew_id": crew_id, "missions": missions})

    return {"crews": crews}


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic monthly report JSON.")
    parser.add_argument("-c", "--crews", type=int, default=8)
    parser.add_argument("--min-missions", type=int, default=2)
    parser.add_argument("--max-missions", type=int, default=6)
    parser.add_argument("-s", "--seed", type=int, default=42)
    parser.add_argument(
        "-o",
        "--output",
        default=os.path.join("web", "sample_report.json"),
    )
    args = parser.parse_args()

    report = generate_report(args.crews, args.min_missions, args.max_missions, args.seed)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Saved report: {args.output}")
    print(f"Crews: {args.crews}")


if __name__ == "__main__":
    main()
