import pickle

from src.ml.model_deployment import ModelDeploymentManager


class TinyModel:
    def __init__(self, label):
        self.label = label

    def predict(self, features):
        return [self.label for _ in features]


def test_model_deployment_and_rollback(tmp_path):
    model_a = tmp_path / "a.pkl"
    model_b = tmp_path / "b.pkl"
    with model_a.open("wb") as h:
        pickle.dump(TinyModel(0), h)
    with model_b.open("wb") as h:
        pickle.dump(TinyModel(1), h)

    manager = ModelDeploymentManager()
    manager.load_model_artifact(version="v1", artifact_path=str(model_a))
    manager.load_model_artifact(version="v2", artifact_path=str(model_b))

    manager.deploy(version="v1")
    manager.deploy(version="v2")
    rolled_back = manager.maybe_auto_rollback(triggered_alerts=["performance_degradation"])

    assert rolled_back is True
    assert manager.predict([[1.0], [2.0]]) == [0, 0]
