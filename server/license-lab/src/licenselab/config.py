from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    db_path: Path = Path(".data/license-lab.sqlite3")
    signing_key_path: Path = Path(".data/server-ed25519.key")
    issuer: str = "https://armorlab.local/licenselab"
    audience: str = "armorlab-licenselab-client"
    lease_seconds: int = 60 * 60
    challenge_seconds: int = 5 * 60
    admin_key: str | None = None
    demo_activation_code: str | None = None
    demo_account_id: str = "demo-account"
    demo_seat_limit: int = 2
    host: str = "127.0.0.1"
    port: int = 8765
    environment: str = "development"

    def __post_init__(self) -> None:
        if not 60 <= self.lease_seconds <= 72 * 60 * 60:
            raise ValueError("lease_seconds must be between 60 seconds and 72 hours")
        if not 30 <= self.challenge_seconds <= 15 * 60:
            raise ValueError("challenge_seconds must be between 30 seconds and 15 minutes")
        if self.demo_seat_limit < 1:
            raise ValueError("demo_seat_limit must be at least 1")
        if not 1 <= self.port <= 65535:
            raise ValueError("port must be between 1 and 65535")
        if self.environment == "production" and self.host not in {"127.0.0.1", "::1", "localhost"}:
            raise ValueError("LicenseLab refuses non-loopback binding in production mode")

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(Path.cwd() / ".env", override=False)
        return cls(
            db_path=Path(os.getenv("ARMORLAB_DB_PATH", ".data/license-lab.sqlite3")),
            signing_key_path=Path(
                os.getenv("ARMORLAB_SIGNING_KEY_PATH", ".data/server-ed25519.key")
            ),
            issuer=os.getenv("ARMORLAB_ISSUER", "https://armorlab.local/licenselab"),
            audience=os.getenv("ARMORLAB_AUDIENCE", "armorlab-licenselab-client"),
            lease_seconds=int(os.getenv("ARMORLAB_LEASE_SECONDS", "3600")),
            challenge_seconds=int(os.getenv("ARMORLAB_CHALLENGE_SECONDS", "300")),
            admin_key=os.getenv("ARMORLAB_ADMIN_KEY") or None,
            demo_activation_code=os.getenv("ARMORLAB_DEMO_ACTIVATION_CODE") or None,
            demo_account_id=os.getenv("ARMORLAB_DEMO_ACCOUNT_ID", "demo-account"),
            demo_seat_limit=int(os.getenv("ARMORLAB_DEMO_SEAT_LIMIT", "2")),
            host=os.getenv("ARMORLAB_HOST", "127.0.0.1"),
            port=int(os.getenv("ARMORLAB_PORT", "8765")),
            environment=os.getenv("ARMORLAB_ENV", "development"),
        )
