from __future__ import annotations

import base64
import hashlib
import os
import re
from pathlib import Path
from typing import Any

import jwt
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)


_B64URL_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def b64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def b64url_decode(value: str) -> bytes:
    if not value or not _B64URL_RE.fullmatch(value):
        raise ValueError("invalid base64url value")
    padded = value + ("=" * (-len(value) % 4))
    return base64.b64decode(padded, altchars=b"-_", validate=True)


def public_key_bytes(key: Ed25519PublicKey) -> bytes:
    return key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def encode_public_key(key: Ed25519PublicKey) -> str:
    return b64url_encode(public_key_bytes(key))


def decode_public_key(value: str) -> Ed25519PublicKey:
    raw = b64url_decode(value)
    if len(raw) != 32:
        raise ValueError("Ed25519 public keys must be exactly 32 bytes")
    return Ed25519PublicKey.from_public_bytes(raw)


def public_key_hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def device_id_for_public_key(value: bytes) -> str:
    return "dev_" + public_key_hash(value)[:32]


def activation_code_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def token_hash(value: str) -> str:
    return hashlib.sha256(value.encode("ascii")).hexdigest()


def load_or_create_signing_key(path: Path, *, allow_create: bool = True) -> Ed25519PrivateKey:
    """Load the local lab signing key, creating a development key when absent."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        if not allow_create:
            raise RuntimeError("signing key is missing; refusing to create one in this mode")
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
        raise RuntimeError("signing key file must contain exactly 32 raw bytes")
    return Ed25519PrivateKey.from_private_bytes(raw)


def proof_message(
    purpose: str,
    challenge_id: str,
    nonce_b64: str,
    device_public_key_hash: str,
    device_id: str,
) -> bytes:
    """Canonical, domain-separated message signed by the enrolled device key."""
    fields = (
        "ARMORLAB-LICENSELAB-DEVICE-PROOF-V1",
        purpose,
        challenge_id,
        nonce_b64,
        device_public_key_hash,
        device_id,
    )
    return "\n".join(fields).encode("utf-8")


def verify_device_proof(
    public_key: Ed25519PublicKey,
    signature_b64: str,
    message: bytes,
) -> bool:
    try:
        public_key.verify(b64url_decode(signature_b64), message)
    except (InvalidSignature, ValueError):
        return False
    return True


def issue_lease_token(
    private_key: Ed25519PrivateKey,
    payload: dict[str, Any],
    *,
    key_id: str,
) -> str:
    return jwt.encode(
        payload,
        private_key,
        algorithm="EdDSA",
        headers={"kid": key_id, "typ": "JWT"},
    )


def verify_lease_token(
    token: str,
    public_key: Ed25519PublicKey,
    *,
    issuer: str,
    audience: str,
    expected_device_key_hash: str,
    max_lease_seconds: int,
) -> dict[str, Any]:
    header = jwt.get_unverified_header(token)
    expected_key_id = hashlib.sha256(public_key_bytes(public_key)).hexdigest()[:16]
    if header.get("alg") != "EdDSA" or header.get("kid") != expected_key_id:
        raise jwt.InvalidTokenError("token key metadata does not match the pinned key")
    if header.get("typ") != "JWT":
        raise jwt.InvalidTokenError("unexpected token type")

    claims = jwt.decode(
        token,
        public_key,
        algorithms=["EdDSA"],
        issuer=issuer,
        audience=audience,
        options={
            "require": [
                "iss",
                "aud",
                "sub",
                "iat",
                "nbf",
                "exp",
                "jti",
                "license_id",
                "device_key_sha256",
                "lease_version",
                "license_type",
            ]
        },
    )
    if claims.get("license_type") != "offline_lease":
        raise jwt.InvalidTokenError("unexpected license type")
    if claims.get("device_key_sha256") != expected_device_key_hash:
        raise jwt.InvalidTokenError("lease is bound to a different device key")
    issued_at = int(claims["iat"])
    expires_at = int(claims["exp"])
    not_before = int(claims["nbf"])
    if expires_at <= issued_at or expires_at - issued_at > max_lease_seconds:
        raise jwt.InvalidTokenError("lease lifetime is outside the permitted bound")
    if not_before < issued_at - 60 or not_before >= expires_at:
        raise jwt.InvalidTokenError("invalid not-before timestamp")
    version = claims.get("lease_version")
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise jwt.InvalidTokenError("invalid lease version")
    return claims
