from __future__ import annotations

from licenselab.config import Settings


def test_settings_loads_dotenv_from_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ARMORLAB_PORT", raising=False)
    (tmp_path / ".env").write_text(
        "ARMORLAB_PORT=9876\nARMORLAB_ENV=test\n",
        encoding="utf-8",
    )

    settings = Settings.from_env()

    assert settings.port == 9876
    assert settings.environment == "test"


def test_settings_rejects_non_loopback_binding():
    import pytest

    with pytest.raises(ValueError, match="loopback"):
        Settings(host="0.0.0.0")


def test_production_mode_refuses_to_create_a_missing_signing_key(tmp_path):
    import pytest

    from licenselab.service import LicenseLabService

    settings = Settings(
        db_path=tmp_path / "production.sqlite3",
        signing_key_path=tmp_path / "missing-production.key",
        environment="production",
    )
    with pytest.raises(RuntimeError, match="refusing to create"):
        LicenseLabService(settings)
