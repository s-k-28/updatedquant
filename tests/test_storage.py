from src.data.storage import upsert_dataframe


class FakeModel:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeQuery:
    def __init__(self, store):
        self.store = store
        self.filters = {}

    def filter_by(self, **filters):
        self.filters = filters
        return self

    def one_or_none(self):
        key = tuple(self.filters.items())
        return self.store.get(key)


class FakeSession:
    def __init__(self):
        self.added = []
        self.store = {}
        self.committed = False

    def query(self, model):
        return FakeQuery(self.store)

    def add(self, obj):
        key = (("event_ts", getattr(obj, "event_ts")), ("ticker", getattr(obj, "ticker")))
        self.store[key] = obj
        self.added.append(obj)

    def commit(self):
        self.committed = True


class FakeDataFrame:
    def to_dict(self, orient="records"):
        return [
            {"event_ts": "2026-01-01T09:30:00Z", "ticker": "AAPL", "last_price": 200.0},
            {"event_ts": "2026-01-01T09:30:00Z", "ticker": "AAPL", "last_price": 201.0},
        ]


def test_upsert_dataframe_updates_duplicates(monkeypatch):
    monkeypatch.setattr("src.data.storage.assert_sqlalchemy_available", lambda: None)

    session = FakeSession()
    affected = upsert_dataframe(
        session,
        FakeModel,
        FakeDataFrame(),
        unique_columns=["event_ts", "ticker"],
    )

    assert affected == 2
    assert session.committed is True
    assert len(session.added) == 1
    key = (("event_ts", "2026-01-01T09:30:00Z"), ("ticker", "AAPL"))
    assert session.store[key].last_price == 201.0
