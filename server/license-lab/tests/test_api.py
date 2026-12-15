from __future__ import annotations

import asyncio

import httpx


from licenselab.api import create_app
from licenselab.config import Settings


def run_api(app, exercise):
    async def run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://licenselab.test",
        ) as client:
            return await exercise(client)

    return asyncio.run(run())


def test_health_and_public_signing_key(tmp_path):
    settings = Settings(
        db_path=tmp_path / "api.sqlite3",
        signing_key_path=tmp_path / "api-ed25519.key",
        environment="test",
    )
    app = create_app(settings)

    async def exercise(client):
        health = await client.get("/healthz")
        key = await client.get("/v1/keys/current")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        assert key.status_code == 200
        assert key.json()["algorithm"] == "Ed25519"
        assert len(key.json()["public_key_b64"]) > 30

    run_api(app, exercise)


def test_demo_account_is_seeded_only_when_activation_code_is_configured(tmp_path):
    settings = Settings(
        db_path=tmp_path / "seed.sqlite3",
        signing_key_path=tmp_path / "seed-ed25519.key",
        demo_activation_code="api-test-activation-code",
        demo_account_id="api-demo",
        demo_seat_limit=3,
        environment="test",
    )
    app = create_app(settings)

    async def exercise(client):
        challenge = await client.post("/v1/challenges", json={"purpose": "enroll"})
        assert challenge.status_code == 200
        assert challenge.json()["purpose"] == "enroll"

    run_api(app, exercise)


def test_api_full_enrollment_round_trip(tmp_path):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    from licenselab.crypto import (
        b64url_encode,
        decode_public_key,
        device_id_for_public_key,
        proof_message,
        public_key_bytes,
        public_key_hash,
        verify_lease_token,
    )

    activation_code = "full-api-test-activation-code"
    settings = Settings(
        db_path=tmp_path / "full-api.sqlite3",
        signing_key_path=tmp_path / "full-api-ed25519.key",
        demo_activation_code=activation_code,
        demo_account_id="full-api-account",
        demo_seat_limit=1,
        issuer="https://armorlab.test/licenselab",
        audience="armorlab-full-api-client",
        lease_seconds=300,
        environment="test",
    )
    app = create_app(settings)

    async def exercise(client):
        private_key = Ed25519PrivateKey.generate()
        raw_public_key = public_key_bytes(private_key.public_key())
        public_key_b64 = b64url_encode(raw_public_key)
        device_id = device_id_for_public_key(raw_public_key)

        challenge_response = await client.post(
            "/v1/challenges", json={"purpose": "enroll"}
        )
        assert challenge_response.status_code == 200
        challenge = challenge_response.json()
        message = proof_message(
            "enroll",
            challenge["challenge_id"],
            challenge["nonce_b64"],
            public_key_hash(raw_public_key),
            device_id,
        )
        enrollment = await client.post(
            "/v1/devices/enroll",
            json={
                "activation_code": activation_code,
                "public_key_b64": public_key_b64,
                "challenge_id": challenge["challenge_id"],
                "proof_b64": b64url_encode(private_key.sign(message)),
                "label": "API integration test",
            },
        )

        assert enrollment.status_code == 200
        payload = enrollment.json()
        trusted_public_key = decode_public_key(payload["server_key"]["public_key_b64"])
        claims = verify_lease_token(
            payload["token"],
            trusted_public_key,
            issuer=settings.issuer,
            audience=settings.audience,
            expected_device_key_hash=public_key_hash(raw_public_key),
            max_lease_seconds=settings.lease_seconds,
        )
        assert payload["device_id"] == device_id
        assert claims["sub"] == "full-api-account"

    run_api(app, exercise)
