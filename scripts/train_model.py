"""Train directional alpha models from a CSV feature file."""

from __future__ import annotations

import argparse
import csv
import json
import pickle
from pathlib import Path

from src.models.alpha_model import EnsembleAlphaModel, LogisticRegressionAlphaModel


def load_feature_csv(path: str, feature_columns: list[str], target_column: str) -> tuple[list[list[float]], list[int]]:
    """Load features and binary target from CSV file."""
    features: list[list[float]] = []
    target: list[int] = []

    with Path(path).open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            features.append([float(row[name]) for name in feature_columns])
            target.append(int(float(row[target_column])))
    return features, target


def main() -> None:
    parser = argparse.ArgumentParser(description="Train QQQ directional alpha model.")
    parser.add_argument("--data", required=True, help="CSV file containing engineered features and target.")
    parser.add_argument("--model", choices=["logistic", "ensemble_rf", "ensemble_gb"], default="logistic")
    parser.add_argument("--features", required=True, help="Comma-separated feature column names.")
    parser.add_argument("--target", default="target_up", help="Binary target column name.")
    parser.add_argument("--artifact", default="models/alpha_model.pkl", help="Output model artifact path.")
    args = parser.parse_args()

    feature_names = [name.strip() for name in args.features.split(",") if name.strip()]
    features, target = load_feature_csv(args.data, feature_names, args.target)

    if args.model == "logistic":
        model = LogisticRegressionAlphaModel(feature_names)
    elif args.model == "ensemble_rf":
        model = EnsembleAlphaModel(feature_names, model_type="random_forest")
    else:
        model = EnsembleAlphaModel(feature_names, model_type="gradient_boosting")

    model.train(features, target)
    predictions = model.predict(features)
    metrics = model.evaluate(predictions, target)

    artifact_path = Path(args.artifact)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    with artifact_path.open("wb") as handle:
        pickle.dump(model, handle)

    print(json.dumps({"artifact": str(artifact_path), "metrics": metrics}, indent=2))


if __name__ == "__main__":
    main()
