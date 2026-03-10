from src.ml.model_monitor import monitor_model


def test_monitor_model_triggers_alerts_when_degraded():
    snapshot = monitor_model(
        actuals=[1, 0, 1, 0],
        predictions=[0, 0, 0, 0],
        trade_pnls=[-50, -20, 10],
        reference_feature_values=[1.0, 1.1, 0.9],
        current_feature_values=[1.5, 1.6, 1.7],
        min_accuracy_threshold=0.6,
        data_drift_threshold=0.1,
        concept_drift_threshold=0.3,
    )

    assert "performance_degradation" in snapshot.alerts
    assert "data_drift_detected" in snapshot.alerts
    assert "concept_drift_detected" in snapshot.alerts
