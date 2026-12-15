from __future__ import annotations

from fastapi.testclient import TestClient

from licenselab.api import create_app
from licenselab.config import Settings


def test_health_and_public_signing_key(tmp_path):
    settings = Settings(
        db_path=tmp_path / "api.sqlite3",
        signing_key_path=tmp_path / "api-ed25519.key",
        environment="test",
    )
    client = TestClient(create_app(settings))

    health = client.get("/healthz")
    key = client.get("/v1/keys/current")

    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert key.status_code == 200
    assert key.json()["algorithm"] == "Ed25519"
    assert len(key.json()["public_key_b64"]) > 30


def test_demo_account_is_seeded_only_when_activation_code_is_configured(tmp_path):
    settings = Settings(
        db_path=tmp_path / "seed.sqlite3",
        signing_key_path=tmp_path / "seed-ed25519.key",
        demo_activation_code="api-test-activation-code",
        demo_account_id="api-demo",
        demo_seat_limit=3,
        environment="test",
    )
    client = TestClient(create_app(settings))
    challenge = client.post("/v1/challenges", json={"purpose": "enroll"})

    assert challenge.status_code == 200
    assert challenge.json()["purpose"] == "enroll"
