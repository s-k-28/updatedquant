from src.data import preprocessing


class FakeSeries:
    def __init__(self, values, index=None):
        self.values = list(values)
        self.index = list(range(len(values))) if index is None else list(index)

    def __or__(self, other):
        return FakeSeries([a or b for a, b in zip(self.values, other.values)], self.index)


class FakeColumn:
    def __init__(self, values):
        self.values = values

    def quantile(self, q):
        ordered = sorted(self.values)
        pos = int((len(ordered) - 1) * q)
        return ordered[pos]

    def lt(self, threshold):
        return FakeSeries([value < threshold for value in self.values])

    def gt(self, threshold):
        return FakeSeries([value > threshold for value in self.values])


class FakeFrame:
    def __init__(self):
        self.index = [0, 1, 2]
        self.columns = {"close": FakeColumn([100.0, 101.0, 400.0])}
        self.called = []

    def __getitem__(self, item):
        return self.columns[item]

    def interpolate(self, method="linear"):
        self.called.append(("interpolate", method))
        return self

    def ffill(self):
        self.called.append(("ffill",))
        return self

    def bfill(self):
        self.called.append(("bfill",))
        return self


def test_handle_missing_values_interpolate_path():
    frame = FakeFrame()
    result = preprocessing.handle_missing_values(frame, strategy="interpolate")

    assert result is frame
    assert frame.called[0] == ("interpolate", "linear")


def test_detect_outliers_iqr(monkeypatch):
    class FakePandas:
        @staticmethod
        def Series(value, index):
            return FakeSeries([value for _ in index], index)

    monkeypatch.setattr(preprocessing, "_require_pandas", lambda: FakePandas)
    frame = FakeFrame()

    mask = preprocessing.detect_outliers_iqr(frame, ["close"])
    assert mask.values == [False, False, True]
