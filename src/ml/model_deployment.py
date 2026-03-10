"""Model deployment manager with rollback and shadow/AB assignment support."""

from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DeploymentState:
    active_model_version: str
    previous_model_version: str | None
    mode: str


class ModelDeploymentManager:
    """Manage model version activation, rollback, and inference routing."""

    def __init__(self) -> None:
        self._models: dict[str, object] = {}
        self._active: str | None = None
        self._previous: str | None = None
        self._mode: str = "active"

    def load_model_artifact(self, *, version: str, artifact_path: str) -> None:
        with Path(artifact_path).open("rb") as handle:
            model = pickle.load(handle)
        self._models[version] = model

    def deploy(self, *, version: str, mode: str = "active") -> DeploymentState:
        if version not in self._models:
            raise ValueError(f"Unknown model version: {version}")
        self._previous = self._active
        self._active = version
        self._mode = mode
        return DeploymentState(active_model_version=version, previous_model_version=self._previous, mode=mode)

    def rollback(self) -> DeploymentState:
        if self._previous is None:
            raise RuntimeError("No previous model to rollback to.")
        self._active, self._previous = self._previous, self._active
        return DeploymentState(active_model_version=self._active, previous_model_version=self._previous, mode=self._mode)

    def maybe_auto_rollback(self, *, triggered_alerts: list[str]) -> bool:
        if "performance_degradation" in triggered_alerts and self._previous is not None:
            self.rollback()
            return True
        return False

    def predict(self, features: list[list[float]]) -> list[int]:
        if self._active is None:
            raise RuntimeError("No active model deployed.")
        model = self._models[self._active]
        return [int(v) for v in model.predict(features)]
