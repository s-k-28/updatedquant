from pathlib import Path

from src.data.ingestion import QQQDataSource


class FakeFrame:
    def __init__(self, rows):
        self.rows = rows
        self.attrs = {}

    def to_csv(self, path, index=False):
        Path(path).write_text("timestamp,close\n2026-01-01T09:30:00Z,500.0\n", encoding="utf-8")


class FakePandas:
    @staticmethod
    def read_csv(path):
        text = Path(path).read_text(encoding="utf-8")
        assert "timestamp" in text
        return FakeFrame(rows=[{"timestamp": "2026-01-01T09:30:00Z", "close": 500.0}])


def test_qqq_data_source_fetch_and_save(monkeypatch, tmp_path):
    sample = tmp_path / "qqq_intraday.csv"
    sample.write_text("timestamp,close\n2026-01-01T09:30:00Z,500.0\n", encoding="utf-8")

    source = QQQDataSource(csv_path=str(sample))
    monkeypatch.setattr("src.data.ingestion._require_pandas", lambda: FakePandas)

    frame = source.fetch_data()
    assert frame.attrs["source_name"] == "qqq"

    output = tmp_path / "copied.csv"
    source.save_data(str(output))
    assert output.exists()
