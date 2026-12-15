from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from licenselab.config import Settings
from licenselab.crypto import (
    b64url_encode,
    decode_public_key,
    device_id_for_public_key,
    proof_message,
    public_key_bytes,
    public_key_hash,
    verify_lease_token,
)


def request_json(base_url: str, method: str, path: str, payload=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(
        base_url.rstrip("/") + path,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LicenseLab returned HTTP {error.code}: {detail}") from error
    except URLError as error:
        raise RuntimeError(f"cannot reach local LicenseLab: {error.reason}") from error


def load_or_create_device_key(path: Path) -> Ed25519PrivateKey:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        key = Ed25519PrivateKey.generate()
        raw = key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )
        try:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            raw = path.read_bytes()
        else:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(raw)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
    if len(raw) != 32:
        raise RuntimeError("demo device key file must contain exactly 32 raw bytes")
    return Ed25519PrivateKey.from_private_bytes(raw)


def main() -> int:
    parser = argparse.ArgumentParser(description="ArmorLab local LicenseLab demo client")
    parser.add_argument("action", choices=("enroll", "renew", "deactivate"))
    parser.add_argument(
        "--base-url",
        default=os.getenv("ARMORLAB_DEMO_BASE_URL", "http://127.0.0.1:8765"),
    )
    args = parser.parse_args()

    settings = Settings.from_env()
    private_key = load_or_create_device_key(Path(".data/demo-device-ed25519.key"))
    raw_public_key = public_key_bytes(private_key.public_key())
    public_key_b64 = b64url_encode(raw_public_key)
    device_id = device_id_for_public_key(raw_public_key)
    key_hash = public_key_hash(raw_public_key)

    if args.action == "enroll":
        activation_code = settings.demo_activation_code
        if not activation_code:
            raise RuntimeError("set ARMORLAB_DEMO_ACTIVATION_CODE in .env before enrollment")
        purpose = "enroll"
    else:
        activation_code = None
        purpose = args.action

    challenge_payload = {"purpose": purpose}
    if purpose != "enroll":
        challenge_payload["device_id"] = device_id
    challenge = request_json(args.base_url, "POST", "/v1/challenges", challenge_payload)
    message = proof_message(
        purpose,
        challenge["challenge_id"],
        challenge["nonce_b64"],
        key_hash,
        device_id,
    )
    signature_b64 = b64url_encode(private_key.sign(message))

    if args.action == "enroll":
        result = request_json(
            args.base_url,
            "POST",
            "/v1/devices/enroll",
            {
                "activation_code": activation_code,
                "public_key_b64": public_key_b64,
                "challenge_id": challenge["challenge_id"],
                "proof_b64": signature_b64,
                "label": "ArmorLab Python demo device",
            },
        )
        trusted_key = decode_public_key(result["server_key"]["public_key_b64"])
        claims = verify_lease_token(
            result["token"],
            trusted_key,
            issuer=settings.issuer,
            audience=settings.audience,
            expected_device_key_hash=key_hash,
            max_lease_seconds=settings.lease_seconds,
        )
        print(
            json.dumps(
                {
                    "status": "enrolled",
                    "device_id": result["device_id"],
                    "license_id": result["license_id"],
                    "lease_version": result["lease_version"],
                    "lease_signature": "valid",
                    "lease_expires_at": claims["exp"],
                },
                indent=2,
            )
        )
        return 0

    if args.action == "renew":
        result = request_json(
            args.base_url,
            "POST",
            "/v1/licenses/renew",
            {
                "device_id": device_id,
                "challenge_id": challenge["challenge_id"],
                "proof_b64": signature_b64,
            },
        )
        trusted_key = decode_public_key(result["server_key"]["public_key_b64"])
        claims = verify_lease_token(
            result["token"],
            trusted_key,
            issuer=settings.issuer,
            audience=settings.audience,
            expected_device_key_hash=key_hash,
            max_lease_seconds=settings.lease_seconds,
        )
        print(
            json.dumps(
                {
                    "status": "renewed",
                    "device_id": device_id,
                    "license_id": result["license_id"],
                    "lease_version": result["lease_version"],
                    "lease_signature": "valid",
                    "lease_expires_at": claims["exp"],
                },
                indent=2,
            )
        )
        return 0

    result = request_json(
        args.base_url,
        "POST",
        "/v1/devices/deactivate",
        {
            "device_id": device_id,
            "challenge_id": challenge["challenge_id"],
            "proof_b64": signature_b64,
        },
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
