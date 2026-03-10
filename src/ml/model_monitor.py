"""Model monitoring for live performance, drift, and alerts."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class MonitoringSnapshot:
    actual_vs_predicted_accuracy: float
    pnl_total: float
    data_drift_score: float
    concept_drift_score: float
    alerts: list[str]


def calculate_accuracy(actuals: list[int], predictions: list[int]) -> float:
    if not actuals:
        return 0.0
    correct = sum(1 for a, p in zip(actuals, predictions) if a == p)
    return correct / len(actuals)


def calculate_pnl_attribution(trade_pnls: list[float]) -> dict[str, float]:
    total = sum(trade_pnls)
    wins = sum(p for p in trade_pnls if p > 0)
    losses = sum(p for p in trade_pnls if p < 0)
    return {"total": total, "wins": wins, "losses": losses}


def data_drift_score(reference_feature_values: list[float], current_feature_values: list[float]) -> float:
    """Simple normalized mean-shift score for feature distribution drift."""
    if not reference_feature_values or not current_feature_values:
        return 0.0
    ref_mean = sum(reference_feature_values) / len(reference_feature_values)
    cur_mean = sum(current_feature_values) / len(current_feature_values)
    denom = max(1e-9, abs(ref_mean))
    return abs(cur_mean - ref_mean) / denom


def concept_drift_score(actuals: list[int], predictions: list[int]) -> float:
    """Concept drift proxy using prediction error rate."""
    acc = calculate_accuracy(actuals, predictions)
    return 1.0 - acc


def monitor_model(
    *,
    actuals: list[int],
    predictions: list[int],
    trade_pnls: list[float],
    reference_feature_values: list[float],
    current_feature_values: list[float],
    min_accuracy_threshold: float = 0.52,
    data_drift_threshold: float = 0.15,
    concept_drift_threshold: float = 0.45,
) -> MonitoringSnapshot:
    """Compute monitoring signals and return alerting snapshot."""
    accuracy = calculate_accuracy(actuals, predictions)
    pnl = calculate_pnl_attribution(trade_pnls)
    d_drift = data_drift_score(reference_feature_values, current_feature_values)
    c_drift = concept_drift_score(actuals, predictions)

    alerts: list[str] = []
    if accuracy < min_accuracy_threshold:
        alerts.append("performance_degradation")
    if d_drift > data_drift_threshold:
        alerts.append("data_drift_detected")
    if c_drift > concept_drift_threshold:
        alerts.append("concept_drift_detected")

    return MonitoringSnapshot(
        actual_vs_predicted_accuracy=accuracy,
        pnl_total=pnl["total"],
        data_drift_score=d_drift,
        concept_drift_score=c_drift,
        alerts=alerts,
    )
