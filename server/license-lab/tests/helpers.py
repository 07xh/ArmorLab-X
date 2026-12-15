from __future__ import annotations

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from licenselab.crypto import (
    b64url_encode,
    proof_message,
    public_key_bytes,
    public_key_hash,
    device_id_for_public_key,
)


def make_device_key():
    return Ed25519PrivateKey.generate()


def make_enrollment_proof(service, private_key, challenge):
    raw_public_key = public_key_bytes(private_key.public_key())
    key_hash = public_key_hash(raw_public_key)
    device_id = device_id_for_public_key(raw_public_key)
    message = proof_message(
        "enroll",
        challenge["challenge_id"],
        challenge["nonce_b64"],
        key_hash,
        device_id,
    )
    return {
        "public_key_b64": b64url_encode(raw_public_key),
        "device_id": device_id,
        "proof_b64": b64url_encode(private_key.sign(message)),
    }


def make_device_proof(private_key, purpose, challenge, device_id):
    raw_public_key = public_key_bytes(private_key.public_key())
    key_hash = public_key_hash(raw_public_key)
    message = proof_message(
        purpose,
        challenge["challenge_id"],
        challenge["nonce_b64"],
        key_hash,
        device_id,
    )
    return b64url_encode(private_key.sign(message))
