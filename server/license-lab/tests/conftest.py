from __future__ import annotations

import pytest

from licenselab.config import Settings
from licenselab.service import LicenseLabService


@pytest.fixture
def settings(tmp_path):
    return Settings(
        db_path=tmp_path / "licenselab.sqlite3",
        signing_key_path=tmp_path / "server-ed25519.key",
        issuer="https://armorlab.test/licenselab",
        audience="armorlab-test-client",
        lease_seconds=300,
        challenge_seconds=120,
        admin_key="test-only-admin-key",
        environment="test",
    )


@pytest.fixture
def service(settings):
    instance = LicenseLabService(settings)
    instance.ensure_account("test-account", "test-activation-code-0001", seat_limit=2)
    return instance
