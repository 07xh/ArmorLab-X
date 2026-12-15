from __future__ import annotations

import hashlib
import secrets
import time
import uuid
from contextlib import closing
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .config import Settings
from .crypto import (
    activation_code_hash,
    b64url_encode,
    decode_public_key,
    device_id_for_public_key,
    encode_public_key,
    issue_lease_token,
    load_or_create_signing_key,
    proof_message,
    public_key_bytes,
    public_key_hash,
    token_hash,
    verify_device_proof,
)
from .db import connect, initialize, transaction
from .errors import (
    AccountInactive,
    ChallengeExpired,
    ChallengeMismatch,
    ChallengeUsed,
    DeviceAlreadyBound,
    DeviceInactive,
    InvalidActivationCode,
    InvalidProof,
    LicenseInactive,
    NotFound,
    SeatLimitExceeded,
)


class LicenseLabService:
    def __init__(self, settings: Settings):
        self.settings = settings
        initialize(settings.db_path)
        self._signing_key: Ed25519PrivateKey = load_or_create_signing_key(
            settings.signing_key_path,
            allow_create=settings.environment != "production",
        )
        self._public_key = self._signing_key.public_key()
        self._public_key_raw = public_key_bytes(self._public_key)
        self.key_id = hashlib.sha256(self._public_key_raw).hexdigest()[:16]

    @property
    def public_signing_key(self):
        """Return the public key used by local clients and tests for verification."""
        return self._public_key

    def ensure_account(self, account_id: str, activation_code: str, seat_limit: int) -> None:
        if not activation_code or len(activation_code) < 16:
            raise ValueError("activation codes must contain at least 16 characters")
        if seat_limit < 1:
            raise ValueError("seat_limit must be positive")
        code_hash = activation_code_hash(activation_code)
        with transaction(self.settings.db_path) as connection:
            existing = connection.execute(
                "SELECT activation_code_hash, seat_limit FROM accounts WHERE id = ?",
                (account_id,),
            ).fetchone()
            if existing is not None:
                if (
                    existing["activation_code_hash"] != code_hash
                    or existing["seat_limit"] != seat_limit
                ):
                    raise ValueError(
                        "demo account already exists with different credentials or seat limit; "
                        "reset the local database explicitly to replace its fixture"
                    )
                return
            connection.execute(
                """
                INSERT INTO accounts(id, activation_code_hash, seat_limit, status, created_at)
                VALUES (?, ?, ?, 'active', ?)
                """,
                (account_id, code_hash, seat_limit, int(time.time())),
            )

    def ensure_demo_account(self) -> None:
        code = self.settings.demo_activation_code
        if code:
            self.ensure_account(
                self.settings.demo_account_id,
                code,
                self.settings.demo_seat_limit,
            )

    def public_key_info(self) -> dict[str, str]:
        return {
            "algorithm": "Ed25519",
            "key_id": self.key_id,
            "public_key_b64": encode_public_key(self._public_key),
            "issuer": self.settings.issuer,
            "audience": self.settings.audience,
        }

    def create_challenge(self, purpose: str, device_id: str | None = None) -> dict[str, Any]:
        if purpose not in {"enroll", "renew", "deactivate"}:
            raise ValueError("unsupported challenge purpose")
        if purpose == "enroll" and device_id is not None:
            raise ValueError("enrollment challenge must not include a device_id")
        if purpose != "enroll" and not device_id:
            raise ValueError("renewal and deactivation challenges require device_id")

        now = int(time.time())
        challenge_id = str(uuid.uuid4())
        nonce_b64 = b64url_encode(secrets.token_bytes(32))
        expires_at = now + self.settings.challenge_seconds
        with transaction(self.settings.db_path) as connection:
            connection.execute(
                """
                INSERT INTO challenges(id, purpose, nonce_b64, device_id, expires_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (challenge_id, purpose, nonce_b64, device_id, expires_at, now),
            )
        return {
            "challenge_id": challenge_id,
            "purpose": purpose,
            "nonce_b64": nonce_b64,
            "device_id": device_id,
            "expires_at": expires_at,
        }

    @staticmethod
    def _load_challenge(
        connection,
        challenge_id: str,
        purpose: str,
        device_id: str | None,
        now: int,
    ):
        challenge = connection.execute(
            "SELECT * FROM challenges WHERE id = ?",
            (challenge_id,),
        ).fetchone()
        if challenge is None:
            raise NotFound("challenge was not found")
        if challenge["consumed_at"] is not None:
            raise ChallengeUsed("challenge has already been consumed")
        if challenge["expires_at"] <= now:
            raise ChallengeExpired("challenge has expired")
        if challenge["purpose"] != purpose or challenge["device_id"] != device_id:
            raise ChallengeMismatch("challenge purpose or device does not match")
        return challenge

    def _issue_lease(
        self,
        connection,
        *,
        account_id: str,
        device_id: str,
        license_id: str,
        lease_version: int,
    ) -> dict[str, Any]:
        now = int(time.time())
        expires_at = now + self.settings.lease_seconds
        lease_jti = str(uuid.uuid4())
        device = connection.execute(
            "SELECT public_key_hash FROM devices WHERE id = ?",
            (device_id,),
        ).fetchone()
        if device is None:
            raise NotFound("device was not found")
        claims = {
            "iss": self.settings.issuer,
            "aud": self.settings.audience,
            "sub": account_id,
            "iat": now,
            "nbf": now,
            "exp": expires_at,
            "jti": lease_jti,
            "license_id": license_id,
            "device_key_sha256": device["public_key_hash"],
            "lease_version": lease_version,
            "license_type": "offline_lease",
        }
        token = issue_lease_token(self._signing_key, claims, key_id=self.key_id)
        connection.execute(
            """
            INSERT INTO leases(id, license_id, version, issued_at, expires_at, token_sha256, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                lease_jti,
                license_id,
                lease_version,
                now,
                expires_at,
                token_hash(token),
                now,
            ),
        )
        return {
            "license_id": license_id,
            "device_id": device_id,
            "lease_version": lease_version,
            "issued_at": now,
            "expires_at": expires_at,
            "token": token,
            "server_key": self.public_key_info(),
        }

    def enroll_device(
        self,
        *,
        activation_code: str,
        public_key_b64: str,
        challenge_id: str,
        proof_b64: str,
        label: str = "",
    ) -> dict[str, Any]:
        try:
            public_key = decode_public_key(public_key_b64)
        except ValueError as error:
            raise InvalidProof("invalid device public key") from error
        raw_public_key = public_key_bytes(public_key)
        key_hash = public_key_hash(raw_public_key)
        device_id = device_id_for_public_key(raw_public_key)
        now = int(time.time())

        with transaction(self.settings.db_path) as connection:
            challenge = self._load_challenge(
                connection, challenge_id, "enroll", None, now
            )
            account = connection.execute(
                "SELECT * FROM accounts WHERE activation_code_hash = ?",
                (activation_code_hash(activation_code),),
            ).fetchone()
            if account is None:
                raise InvalidActivationCode("activation code is invalid")
            if account["status"] != "active":
                raise AccountInactive("account is not active")

            message = proof_message(
                "enroll",
                challenge["id"],
                challenge["nonce_b64"],
                key_hash,
                device_id,
            )
            if not verify_device_proof(public_key, proof_b64, message):
                raise InvalidProof("device-key proof of possession did not verify")

            existing = connection.execute(
                "SELECT * FROM devices WHERE public_key_hash = ?",
                (key_hash,),
            ).fetchone()
            if existing is not None and existing["account_id"] != account["id"]:
                raise DeviceAlreadyBound("device key is already bound to another account")

            if existing is None or existing["status"] != "active":
                active_count = connection.execute(
                    "SELECT COUNT(*) AS n FROM devices WHERE account_id = ? AND status = 'active'",
                    (account["id"],),
                ).fetchone()["n"]
                if active_count >= account["seat_limit"]:
                    raise SeatLimitExceeded("all device seats for this account are in use")

            if existing is None:
                connection.execute(
                    """
                    INSERT INTO devices(
                        id, account_id, public_key_b64, public_key_hash, label,
                        status, enrolled_at, last_seen_at
                    ) VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
                    """,
                    (
                        device_id,
                        account["id"],
                        public_key_b64,
                        key_hash,
                        label,
                        now,
                        now,
                    ),
                )
            else:
                connection.execute(
                    """
                    UPDATE devices
                    SET status = 'active', label = ?, last_seen_at = ?
                    WHERE id = ?
                    """,
                    (label, now, device_id),
                )

            active_license = connection.execute(
                """
                SELECT * FROM licenses
                WHERE device_id = ? AND status = 'active'
                ORDER BY created_at DESC LIMIT 1
                """,
                (device_id,),
            ).fetchone()
            if active_license is None:
                license_id = str(uuid.uuid4())
                connection.execute(
                    """
                    INSERT INTO licenses(id, device_id, status, lease_version, created_at)
                    VALUES (?, ?, 'active', 0, ?)
                    """,
                    (license_id, device_id, now),
                )
                next_version = 1
            else:
                license_id = active_license["id"]
                next_version = active_license["lease_version"] + 1

            connection.execute(
                "UPDATE licenses SET lease_version = ? WHERE id = ?",
                (next_version, license_id),
            )
            connection.execute(
                "UPDATE challenges SET consumed_at = ? WHERE id = ?",
                (now, challenge_id),
            )
            return self._issue_lease(
                connection,
                account_id=account["id"],
                device_id=device_id,
                license_id=license_id,
                lease_version=next_version,
            )

    def renew_device(
        self,
        *,
        device_id: str,
        challenge_id: str,
        proof_b64: str,
    ) -> dict[str, Any]:
        now = int(time.time())
        with transaction(self.settings.db_path) as connection:
            challenge = self._load_challenge(
                connection, challenge_id, "renew", device_id, now
            )
            device = connection.execute(
                "SELECT * FROM devices WHERE id = ?",
                (device_id,),
            ).fetchone()
            if device is None:
                raise NotFound("device was not found")
            if device["status"] != "active":
                raise DeviceInactive("device is not active")
            public_key = decode_public_key(device["public_key_b64"])
            message = proof_message(
                "renew",
                challenge["id"],
                challenge["nonce_b64"],
                device["public_key_hash"],
                device_id,
            )
            if not verify_device_proof(public_key, proof_b64, message):
                raise InvalidProof("device-key proof of possession did not verify")

            account = connection.execute(
                "SELECT * FROM accounts WHERE id = ?",
                (device["account_id"],),
            ).fetchone()
            if account is None:
                raise NotFound("account was not found")
            if account["status"] != "active":
                raise AccountInactive("account is not active")
            license_row = connection.execute(
                """
                SELECT * FROM licenses
                WHERE device_id = ? AND status = 'active'
                ORDER BY created_at DESC LIMIT 1
                """,
                (device_id,),
            ).fetchone()
            if license_row is None:
                raise LicenseInactive("device has no active license")

            next_version = license_row["lease_version"] + 1
            connection.execute(
                "UPDATE licenses SET lease_version = ? WHERE id = ?",
                (next_version, license_row["id"]),
            )
            connection.execute(
                "UPDATE devices SET last_seen_at = ? WHERE id = ?",
                (now, device_id),
            )
            connection.execute(
                "UPDATE challenges SET consumed_at = ? WHERE id = ?",
                (now, challenge_id),
            )
            return self._issue_lease(
                connection,
                account_id=account["id"],
                device_id=device_id,
                license_id=license_row["id"],
                lease_version=next_version,
            )

    def deactivate_device(
        self,
        *,
        device_id: str,
        challenge_id: str,
        proof_b64: str,
    ) -> dict[str, str]:
        now = int(time.time())
        with transaction(self.settings.db_path) as connection:
            challenge = self._load_challenge(
                connection, challenge_id, "deactivate", device_id, now
            )
            device = connection.execute(
                "SELECT * FROM devices WHERE id = ?",
                (device_id,),
            ).fetchone()
            if device is None:
                raise NotFound("device was not found")
            public_key = decode_public_key(device["public_key_b64"])
            message = proof_message(
                "deactivate",
                challenge["id"],
                challenge["nonce_b64"],
                device["public_key_hash"],
                device_id,
            )
            if not verify_device_proof(public_key, proof_b64, message):
                raise InvalidProof("device-key proof of possession did not verify")
            connection.execute(
                "UPDATE devices SET status = 'deactivated', last_seen_at = ? WHERE id = ?",
                (now, device_id),
            )
            connection.execute(
                """
                UPDATE licenses SET status = 'revoked', revoked_at = ?
                WHERE device_id = ? AND status = 'active'
                """,
                (now, device_id),
            )
            connection.execute(
                "UPDATE challenges SET consumed_at = ? WHERE id = ?",
                (now, challenge_id),
            )
            return {"device_id": device_id, "status": "deactivated"}

    def admin_revoke_device(self, device_id: str) -> dict[str, str]:
        now = int(time.time())
        with transaction(self.settings.db_path) as connection:
            device = connection.execute(
                "SELECT id FROM devices WHERE id = ?",
                (device_id,),
            ).fetchone()
            if device is None:
                raise NotFound("device was not found")
            connection.execute(
                "UPDATE devices SET status = 'revoked', last_seen_at = ? WHERE id = ?",
                (now, device_id),
            )
            connection.execute(
                """
                UPDATE licenses SET status = 'revoked', revoked_at = ?
                WHERE device_id = ? AND status = 'active'
                """,
                (now, device_id),
            )
        return {"device_id": device_id, "status": "revoked"}

    def account_device_counts(self, account_id: str) -> dict[str, int]:
        with closing(connect(self.settings.db_path)) as connection:
            row = connection.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active
                FROM devices WHERE account_id = ?
                """,
                (account_id,),
            ).fetchone()
            if row is None:
                raise NotFound("account was not found")
            return {"total": row["total"], "active": row["active"] or 0}
