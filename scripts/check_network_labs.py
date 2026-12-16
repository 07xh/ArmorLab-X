#!/usr/bin/env python3
"""Validate the NetworkLab catalog and first-party Compose isolation profile."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "labs" / "catalog.toml"
DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
VALID_STATUSES = {"candidate", "audited", "verified", "reference-only", "deferred"}


def main() -> int:
    errors: list[str] = []
    try:
        data = tomllib.loads(CATALOG.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(f"Network lab catalog: FAILED ({exc})")
        return 1

    labs = data.get("labs")
    if data.get("schema_version") != 1 or not isinstance(labs, list) or not labs:
        print("Network lab catalog: FAILED (invalid schema or empty labs list)")
        return 1

    seen: set[str] = set()
    for lab in labs:
        lab_id = lab.get("id")
        if not isinstance(lab_id, str) or not lab_id or lab_id in seen:
            errors.append(f"invalid or duplicate lab ID: {lab_id!r}")
            continue
        seen.add(lab_id)
        if lab.get("status") not in VALID_STATUSES:
            errors.append(f"{lab_id}: invalid status {lab.get('status')!r}")
        if lab.get("status") == "verified":
            if lab.get("upstream_ref") in (None, "", "UNPINNED"):
                errors.append(f"{lab_id}: verified lab must pin an upstream ref")
            if not DIGEST.fullmatch(str(lab.get("image_digest", ""))):
                errors.append(f"{lab_id}: verified lab must pin an OCI sha256 digest")
            if lab.get("requires_security_review") is True:
                errors.append(f"{lab_id}: verified lab still requires security review")

    juice = next((lab for lab in labs if lab.get("id") == "juice-shop"), None)
    if juice is None:
        errors.append("missing juice-shop catalog entry")
    else:
        if juice.get("upstream_ref") != "v20.5.0":
            errors.append("juice-shop upstream_ref must be the reviewed v20.5.0 release")
        if juice.get("status") != "candidate":
            errors.append("juice-shop must remain candidate until digest and runtime acceptance pass")
        if juice.get("image_digest") != "UNPINNED":
            errors.append("juice-shop digest status must remain explicit until verified")
        compose_rel = juice.get("compose_file")
        if not isinstance(compose_rel, str):
            errors.append("juice-shop must declare its staged Compose file")
        else:
            compose_path = (ROOT / compose_rel).resolve()
            if not compose_path.is_relative_to(ROOT) or not compose_path.is_file():
                errors.append("juice-shop Compose path is missing or outside repository")
            else:
                compose = compose_path.read_text(encoding="utf-8")
                required = {
                    "loopback-only host binding": "127.0.0.1:3000:3000",
                    "internal Docker network": "internal: true",
                    "drop all capabilities": "- ALL",
                    "no-new-privileges": "no-new-privileges:true",
                    "memory limit": "mem_limit:",
                    "CPU limit": "cpus:",
                    "PID limit": "pids_limit:",
                    "healthcheck": "healthcheck:",
                }
                for label, marker in required.items():
                    if marker not in compose:
                        errors.append(f"juice-shop Compose missing {label}")
                forbidden = {
                    "Docker Socket": "docker.sock",
                    "host network": "network_mode: host",
                    "privileged mode": "privileged: true",
                    "extra capabilities": "cap_add:",
                    "host device mapping": "devices:",
                    "wildcard host binding": "0.0.0.0:",
                }
                for label, marker in forbidden.items():
                    if marker in compose:
                        errors.append(f"juice-shop Compose contains forbidden {label}")
                if re.search(r"(?m)^\s*image:\s+\S+:latest\s*$", compose):
                    errors.append("juice-shop Compose must not use a floating latest tag")
                image_ref = juice.get("image_ref")
                if not isinstance(image_ref, str) or f"image: {image_ref}" not in compose:
                    errors.append("juice-shop Compose image must match catalog image_ref")
                if not isinstance(image_ref, str) or "latest" in image_ref:
                    errors.append("juice-shop image_ref must not be a floating latest tag")
                if juice.get("host_bind") != "127.0.0.1:3000":
                    errors.append("juice-shop host_bind must be loopback-only")
                if juice.get("outbound_policy") != "blocked":
                    errors.append("juice-shop outbound_policy must be blocked")

    if errors:
        print("Network lab validation: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Network lab validation: OK ({len(labs)} catalog entries; Juice Shop remains candidate)")
    print("No runtime or host Docker verification is implied by this static check.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
