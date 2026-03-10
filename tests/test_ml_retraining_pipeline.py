from pathlib import Path

from src.ml.retraining_pipeline import retrain_model


class FakeModel:
    def train(self, features, target):
        self.trained = True

    def predict(self, features):
        return [1 for _ in features]

    def evaluate(self, predictions, actuals):
        correct = sum(1 for p, a in zip(predictions, actuals) if p == a)
        return {"accuracy": correct / len(actuals) if actuals else 0.0}


def test_retrain_model_saves_artifact(tmp_path):
    csv_file = tmp_path / "dataset.csv"
    csv_file.write_text("f1,f2,target\n1,2,1\n2,3,1\n3,4,0\n4,5,1\n", encoding="utf-8")

    artifact = tmp_path / "model.pkl"
    result = retrain_model(
        model=FakeModel(),
        dataset_path=str(csv_file),
        feature_cols=["f1", "f2"],
        target_col="target",
        artifact_path=str(artifact),
    )

    assert Path(result.model_path).exists()
    assert result.train_rows > 0
    assert result.holdout_rows > 0
