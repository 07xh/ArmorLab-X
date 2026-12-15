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
