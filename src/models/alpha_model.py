"""Alpha model interfaces and concrete directional models."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence


FeatureMatrix = Sequence[Sequence[float]]
TargetVector = Sequence[int]


def _import_sklearn():
    import importlib

    linear_model = importlib.import_module("sklearn.linear_model")
    ensemble = importlib.import_module("sklearn.ensemble")
    metrics = importlib.import_module("sklearn.metrics")
    return linear_model, ensemble, metrics


class BaseAlphaModel(ABC):
    """Standardized interface for directional alpha models."""

    def __init__(self, feature_names: list[str]) -> None:
        self.feature_names = feature_names
        self.is_trained = False

    @abstractmethod
    def train(self, features: FeatureMatrix, target: TargetVector) -> None:
        """Train the model on feature matrix and binary target labels."""

    @abstractmethod
    def predict(self, features: FeatureMatrix) -> list[int]:
        """Predict binary directional movement labels."""

    @abstractmethod
    def evaluate(self, predictions: Sequence[int], actuals: Sequence[int]) -> dict[str, float]:
        """Return evaluation metrics for model predictions."""


class LogisticRegressionAlphaModel(BaseAlphaModel):
    """Baseline directional classifier using logistic regression."""

    def __init__(self, feature_names: list[str], *, random_state: int = 42, max_iter: int = 500) -> None:
        super().__init__(feature_names)
        self.random_state = random_state
        self.max_iter = max_iter
        self.model = None

    def train(self, features: FeatureMatrix, target: TargetVector) -> None:
        linear_model, _, _ = _import_sklearn()
        self.model = linear_model.LogisticRegression(random_state=self.random_state, max_iter=self.max_iter)
        self.model.fit(features, target)
        self.is_trained = True

    def predict(self, features: FeatureMatrix) -> list[int]:
        if not self.is_trained or self.model is None:
            raise RuntimeError("Model must be trained before prediction.")
        return [int(value) for value in self.model.predict(features)]

    def evaluate(self, predictions: Sequence[int], actuals: Sequence[int]) -> dict[str, float]:
        _, _, metrics = _import_sklearn()
        return {
            "accuracy": float(metrics.accuracy_score(actuals, predictions)),
            "precision": float(metrics.precision_score(actuals, predictions, zero_division=0)),
            "recall": float(metrics.recall_score(actuals, predictions, zero_division=0)),
            "f1": float(metrics.f1_score(actuals, predictions, zero_division=0)),
        }


class EnsembleAlphaModel(BaseAlphaModel):
    """Ensemble directional classifier for broader alpha signal coverage."""

    def __init__(
        self,
        feature_names: list[str],
        *,
        random_state: int = 42,
        n_estimators: int = 200,
        model_type: str = "random_forest",
    ) -> None:
        super().__init__(feature_names)
        self.random_state = random_state
        self.n_estimators = n_estimators
        self.model_type = model_type
        self.model = None

    def train(self, features: FeatureMatrix, target: TargetVector) -> None:
        _, ensemble, _ = _import_sklearn()
        if self.model_type == "random_forest":
            self.model = ensemble.RandomForestClassifier(
                n_estimators=self.n_estimators,
                random_state=self.random_state,
                max_depth=6,
                min_samples_leaf=10,
            )
        elif self.model_type == "gradient_boosting":
            self.model = ensemble.GradientBoostingClassifier(
                n_estimators=self.n_estimators,
                random_state=self.random_state,
                learning_rate=0.05,
                max_depth=3,
            )
        else:
            raise ValueError("model_type must be 'random_forest' or 'gradient_boosting'.")

        self.model.fit(features, target)
        self.is_trained = True

    def predict(self, features: FeatureMatrix) -> list[int]:
        if not self.is_trained or self.model is None:
            raise RuntimeError("Model must be trained before prediction.")
        return [int(value) for value in self.model.predict(features)]

    def evaluate(self, predictions: Sequence[int], actuals: Sequence[int]) -> dict[str, float]:
        _, _, metrics = _import_sklearn()
        return {
            "accuracy": float(metrics.accuracy_score(actuals, predictions)),
            "precision": float(metrics.precision_score(actuals, predictions, zero_division=0)),
            "recall": float(metrics.recall_score(actuals, predictions, zero_division=0)),
            "f1": float(metrics.f1_score(actuals, predictions, zero_division=0)),
        }
