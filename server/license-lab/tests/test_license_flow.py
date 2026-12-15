from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import jwt
import pytest

from licenselab.crypto import (
    decode_public_key,
    public_key_bytes,
    public_key_hash,
    verify_lease_token,
)
from licenselab.errors import (
    ChallengeUsed,
    DeviceInactive,
    InvalidProof,
    SeatLimitExceeded,
)
from licenselab.service import LicenseLabService

from .helpers import make_device_key, make_device_proof, make_enrollment_proof


ACTIVATION_CODE = "test-activation-code-0001"


def enroll(service: LicenseLabService, private_key, label="test device"):
    challenge = service.create_challenge("enroll")
    proof = make_enrollment_proof(service, private_key, challenge)
    lease = service.enroll_device(
        activation_code=ACTIVATION_CODE,
        public_key_b64=proof["public_key_b64"],
        challenge_id=challenge["challenge_id"],
        proof_b64=proof["proof_b64"],
        label=label,
    )
    return proof, lease


def test_enrollment_issues_device_bound_signed_lease(service):
    private_key = make_device_key()
    proof, lease = enroll(service, private_key)

    public_key = decode_public_key(proof["public_key_b64"])
    claims = verify_lease_token(
        lease["token"],
        service.public_signing_key,
        issuer=service.settings.issuer,
        audience=service.settings.audience,
        expected_device_key_hash=public_key_hash(public_key_bytes(public_key)),
        max_lease_seconds=service.settings.lease_seconds,
    )

    assert lease["device_id"] == proof["device_id"]
    assert claims["sub"] == "test-account"
    assert claims["license_id"] == lease["license_id"]
    assert claims["lease_version"] == 1
    assert claims["license_type"] == "offline_lease"
    assert service.account_device_counts("test-account") == {"total": 1, "active": 1}


def test_challenge_is_one_time(service):
    private_key = make_device_key()
    challenge = service.create_challenge("enroll")
    proof = make_enrollment_proof(service, private_key, challenge)
    request = {
        "activation_code": ACTIVATION_CODE,
        "public_key_b64": proof["public_key_b64"],
        "challenge_id": challenge["challenge_id"],
        "proof_b64": proof["proof_b64"],
    }
    service.enroll_device(**request)
    with pytest.raises(ChallengeUsed):
        service.enroll_device(**request)


def test_invalid_device_signature_does_not_enroll(service):
    private_key = make_device_key()
    challenge = service.create_challenge("enroll")
    proof = make_enrollment_proof(service, private_key, challenge)
    other_key = make_device_key()
    bad_signature = make_device_proof(other_key, "enroll", challenge, proof["device_id"])

    with pytest.raises(InvalidProof):
        service.enroll_device(
            activation_code=ACTIVATION_CODE,
            public_key_b64=proof["public_key_b64"],
            challenge_id=challenge["challenge_id"],
            proof_b64=bad_signature,
        )

    assert service.account_device_counts("test-account") == {"total": 0, "active": 0}


def test_seat_limit_is_enforced(service):
    service.ensure_account("single-seat", "single-seat-activation-code", seat_limit=1)

    first_key = make_device_key()
    first_challenge = service.create_challenge("enroll")
    first_proof = make_enrollment_proof(service, first_key, first_challenge)
    service.enroll_device(
        activation_code="single-seat-activation-code",
        public_key_b64=first_proof["public_key_b64"],
        challenge_id=first_challenge["challenge_id"],
        proof_b64=first_proof["proof_b64"],
    )

    second_key = make_device_key()
    second_challenge = service.create_challenge("enroll")
    second_proof = make_enrollment_proof(service, second_key, second_challenge)
    with pytest.raises(SeatLimitExceeded):
        service.enroll_device(
            activation_code="single-seat-activation-code",
            public_key_b64=second_proof["public_key_b64"],
            challenge_id=second_challenge["challenge_id"],
            proof_b64=second_proof["proof_b64"],
        )

    assert service.account_device_counts("single-seat") == {"total": 1, "active": 1}


def test_renewal_requires_device_proof_and_increments_lease_version(service):
    private_key = make_device_key()
    proof, first_lease = enroll(service, private_key)
    challenge = service.create_challenge("renew", proof["device_id"])
    signature = make_device_proof(private_key, "renew", challenge, proof["device_id"])

    renewed = service.renew_device(
        device_id=proof["device_id"],
        challenge_id=challenge["challenge_id"],
        proof_b64=signature,
    )

    assert renewed["license_id"] == first_lease["license_id"]
    assert renewed["lease_version"] == first_lease["lease_version"] + 1
    assert renewed["expires_at"] >= first_lease["expires_at"]


def test_deactivated_device_cannot_renew(service):
    private_key = make_device_key()
    proof, _ = enroll(service, private_key)
    challenge = service.create_challenge("deactivate", proof["device_id"])
    signature = make_device_proof(private_key, "deactivate", challenge, proof["device_id"])
    service.deactivate_device(
        device_id=proof["device_id"],
        challenge_id=challenge["challenge_id"],
        proof_b64=signature,
    )

    renew_challenge = service.create_challenge("renew", proof["device_id"])
    renew_signature = make_device_proof(
        private_key, "renew", renew_challenge, proof["device_id"]
    )
    with pytest.raises(DeviceInactive):
        service.renew_device(
            device_id=proof["device_id"],
            challenge_id=renew_challenge["challenge_id"],
            proof_b64=renew_signature,
        )


def test_modified_lease_token_is_rejected(service):
    private_key = make_device_key()
    proof, lease = enroll(service, private_key)
    public_key = decode_public_key(proof["public_key_b64"])
    altered = lease["token"][:-1] + ("A" if lease["token"][-1] != "A" else "B")

    with pytest.raises(jwt.InvalidTokenError):
        verify_lease_token(
            altered,
            service._public_key,
            issuer=service.settings.issuer,
            audience=service.settings.audience,
            expected_device_key_hash=public_key_hash(public_key_bytes(public_key)),
            max_lease_seconds=service.settings.lease_seconds,
        )


def test_concurrent_enrollment_never_exceeds_seat_limit(settings):
    service = LicenseLabService(settings)
    service.ensure_account("race-account", "race-account-activation-code", seat_limit=1)

    def attempt_enrollment(_):
        private_key = make_device_key()
        challenge = service.create_challenge("enroll")
        proof = make_enrollment_proof(service, private_key, challenge)
        try:
            service.enroll_device(
                activation_code="race-account-activation-code",
                public_key_b64=proof["public_key_b64"],
                challenge_id=challenge["challenge_id"],
                proof_b64=proof["proof_b64"],
            )
            return "enrolled"
        except SeatLimitExceeded:
            return "seat_limit"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(attempt_enrollment, range(2)))

    assert sorted(results) == ["enrolled", "seat_limit"]
    assert service.account_device_counts("race-account") == {"total": 1, "active": 1}


def test_reenrolling_same_active_device_does_not_consume_another_seat(service):
    private_key = make_device_key()
    first_proof, first_lease = enroll(service, private_key)
    second_proof, second_lease = enroll(service, private_key)

    assert second_proof["device_id"] == first_proof["device_id"]
    assert second_lease["license_id"] == first_lease["license_id"]
    assert second_lease["lease_version"] == first_lease["lease_version"] + 1
    assert service.account_device_counts("test-account") == {"total": 1, "active": 1}


def test_lease_is_bound_to_the_expected_device_key(service):
    private_key = make_device_key()
    _, lease = enroll(service, private_key)
    another_key = make_device_key()

    with pytest.raises(jwt.InvalidTokenError):
        verify_lease_token(
            lease["token"],
            service.public_signing_key,
            issuer=service.settings.issuer,
            audience=service.settings.audience,
            expected_device_key_hash=public_key_hash(
                public_key_bytes(another_key.public_key())
            ),
            max_lease_seconds=service.settings.lease_seconds,
        )


def test_lease_rejects_wrong_audience(service):
    private_key = make_device_key()
    proof, lease = enroll(service, private_key)
    public_key = decode_public_key(proof["public_key_b64"])

    with pytest.raises(jwt.InvalidTokenError):
        verify_lease_token(
            lease["token"],
            service.public_signing_key,
            issuer=service.settings.issuer,
            audience="some-other-client",
            expected_device_key_hash=public_key_hash(public_key_bytes(public_key)),
            max_lease_seconds=service.settings.lease_seconds,
        )


def test_admin_revocation_blocks_future_renewal(service):
    private_key = make_device_key()
    proof, _ = enroll(service, private_key)
    service.admin_revoke_device(proof["device_id"])

    challenge = service.create_challenge("renew", proof["device_id"])
    signature = make_device_proof(private_key, "renew", challenge, proof["device_id"])
    with pytest.raises(DeviceInactive):
        service.renew_device(
            device_id=proof["device_id"],
            challenge_id=challenge["challenge_id"],
            proof_b64=signature,
        )
