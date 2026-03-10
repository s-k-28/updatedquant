from src.config.settings import get_settings


def test_settings_database_url_from_env(monkeypatch):
    monkeypatch.setenv("DB_HOST", "db")
    monkeypatch.setenv("DB_PORT", "5433")
    monkeypatch.setenv("DB_NAME", "quant")
    monkeypatch.setenv("DB_USER", "quant_user")
    monkeypatch.setenv("DB_PASSWORD", "secret")

    get_settings.cache_clear()
    settings = get_settings()

    assert settings.database_url == "postgresql+psycopg2://quant_user:secret@db:5433/quant"


def test_settings_core_keys(monkeypatch):
    monkeypatch.setenv("API_KEY", "abc123")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("DATA_DIR", "custom_data")

    get_settings.cache_clear()
    settings = get_settings()

    assert settings.api_key == "abc123"
    assert settings.log_level == "DEBUG"
    assert settings.data_dir == "custom_data"
