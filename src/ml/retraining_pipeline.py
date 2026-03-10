"""Automated retraining pipeline for predictive alpha models."""

from __future__ import annotations

import csv
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class RetrainingResult:
    model_path: str
    train_rows: int
    holdout_rows: int
    holdout_accuracy: float


def load_dataset(path: str) -> list[dict[str, float]]:
    """Load tabular dataset from CSV into list-of-dicts."""
    rows: list[dict[str, float]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append({k: float(v) for k, v in row.items()})
    return rows


def split_train_holdout(rows: list[dict[str, float]], *, holdout_fraction: float = 0.2) -> tuple[list[dict[str, float]], list[dict[str, float]]]:
    """Split rows into train and holdout segments using temporal order."""
    if not rows:
        return [], []
    split_index = int(len(rows) * (1.0 - holdout_fraction))
    split_index = max(1, min(len(rows) - 1, split_index))
    return rows[:split_index], rows[split_index:]


def _extract_xy(rows: list[dict[str, float]], feature_cols: list[str], target_col: str) -> tuple[list[list[float]], list[int]]:
    features = [[row[col] for col in feature_cols] for row in rows]
    target = [int(row[target_col]) for row in rows]
    return features, target


def retrain_model(
    *,
    model: Any,
    dataset_path: str,
    feature_cols: list[str],
    target_col: str,
    artifact_path: str,
) -> RetrainingResult:
    """Retrain given model, evaluate holdout, and persist artifact."""
    rows = load_dataset(dataset_path)
    train_rows, holdout_rows = split_train_holdout(rows)

    x_train, y_train = _extract_xy(train_rows, feature_cols, target_col)
    x_holdout, y_holdout = _extract_xy(holdout_rows, feature_cols, target_col)

    model.train(x_train, y_train)
    preds = model.predict(x_holdout)
    metrics = model.evaluate(preds, y_holdout)
    accuracy = float(metrics.get("accuracy", 0.0))

    artifact = Path(artifact_path)
    artifact.parent.mkdir(parents=True, exist_ok=True)
    with artifact.open("wb") as handle:
        pickle.dump(model, handle)

    return RetrainingResult(
        model_path=str(artifact),
        train_rows=len(train_rows),
        holdout_rows=len(holdout_rows),
        holdout_accuracy=accuracy,
    )
