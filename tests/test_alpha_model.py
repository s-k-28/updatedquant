from src.models import alpha_model


class FakeEstimator:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.fitted = False

    def fit(self, features, target):
        self.fitted = True
        self.target = list(target)

    def predict(self, features):
        return [1 if row[0] >= 0 else 0 for row in features]


class FakeLinearModelModule:
    LogisticRegression = FakeEstimator


class FakeEnsembleModule:
    RandomForestClassifier = FakeEstimator
    GradientBoostingClassifier = FakeEstimator


class FakeMetrics:
    @staticmethod
    def accuracy_score(actuals, predictions):
        matches = sum(1 for a, p in zip(actuals, predictions) if a == p)
        return matches / len(actuals)

    @staticmethod
    def precision_score(actuals, predictions, zero_division=0):
        tp = sum(1 for a, p in zip(actuals, predictions) if a == 1 and p == 1)
        fp = sum(1 for a, p in zip(actuals, predictions) if a == 0 and p == 1)
        return zero_division if (tp + fp) == 0 else tp / (tp + fp)

    @staticmethod
    def recall_score(actuals, predictions, zero_division=0):
        tp = sum(1 for a, p in zip(actuals, predictions) if a == 1 and p == 1)
        fn = sum(1 for a, p in zip(actuals, predictions) if a == 1 and p == 0)
        return zero_division if (tp + fn) == 0 else tp / (tp + fn)

    @staticmethod
    def f1_score(actuals, predictions, zero_division=0):
        precision = FakeMetrics.precision_score(actuals, predictions, zero_division=zero_division)
        recall = FakeMetrics.recall_score(actuals, predictions, zero_division=zero_division)
        return zero_division if (precision + recall) == 0 else 2 * precision * recall / (precision + recall)


class FakeMetricsModule:
    accuracy_score = FakeMetrics.accuracy_score
    precision_score = FakeMetrics.precision_score
    recall_score = FakeMetrics.recall_score
    f1_score = FakeMetrics.f1_score


def test_logistic_model_train_predict_evaluate(monkeypatch):
    monkeypatch.setattr(alpha_model, "_import_sklearn", lambda: (FakeLinearModelModule, FakeEnsembleModule, FakeMetricsModule))

    model = alpha_model.LogisticRegressionAlphaModel(["vwap_dev", "rsi"])
    x = [[-1.0, 30.0], [2.0, 70.0], [1.5, 65.0]]
    y = [0, 1, 1]

    model.train(x, y)
    preds = model.predict(x)
    metrics = model.evaluate(preds, y)

    assert model.is_trained is True
    assert preds == [0, 1, 1]
    assert round(metrics["accuracy"], 4) == 1.0


def test_ensemble_model_supports_gradient_boosting(monkeypatch):
    monkeypatch.setattr(alpha_model, "_import_sklearn", lambda: (FakeLinearModelModule, FakeEnsembleModule, FakeMetricsModule))

    model = alpha_model.EnsembleAlphaModel(["atr", "roc"], model_type="gradient_boosting")
    x = [[-0.1, -1.0], [0.2, 0.5]]
    y = [0, 1]

    model.train(x, y)
    preds = model.predict(x)
    assert preds == [0, 1]


def test_ensemble_invalid_type_raises(monkeypatch):
    monkeypatch.setattr(alpha_model, "_import_sklearn", lambda: (FakeLinearModelModule, FakeEnsembleModule, FakeMetricsModule))

    model = alpha_model.EnsembleAlphaModel(["atr"], model_type="bad_type")
    try:
        model.train([[0.1]], [1])
        raise AssertionError("Expected ValueError")
    except ValueError:
        pass
