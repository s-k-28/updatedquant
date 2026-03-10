from pathlib import Path

from scripts.train_model import load_feature_csv


def test_load_feature_csv_reads_features_and_target(tmp_path):
    csv_path = tmp_path / "features.csv"
    csv_path.write_text(
        "vwap_dev,rsi,target_up\n0.1,55,1\n-0.2,45,0\n",
        encoding="utf-8",
    )

    features, target = load_feature_csv(str(csv_path), ["vwap_dev", "rsi"], "target_up")

    assert features == [[0.1, 55.0], [-0.2, 45.0]]
    assert target == [1, 0]


def test_load_feature_csv_missing_file_raises(tmp_path):
    missing = tmp_path / "missing.csv"

    try:
        load_feature_csv(str(missing), ["a"], "target")
        raise AssertionError("Expected FileNotFoundError")
    except FileNotFoundError:
        pass
