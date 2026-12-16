#!/usr/bin/env python3
"""Allow-listed Docker Compose runner for verified ArmorLab-X network labs.

The canonical catalog is labs/catalog.toml. Candidate or unpinned targets are
never started. This CLI does not accept arbitrary Compose paths or Docker args.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "labs" / "catalog.toml"
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")

ACTIONS = {
    "start": ["up", "-d", "--pull", "missing"],
    "stop": ["down", "--remove-orphans"],
    "status": ["ps"],
    "reset": ["down", "--volumes", "--remove-orphans"],
}


def load_catalog() -> dict[str, Any]:
    try:
        data = tomllib.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise RuntimeError(f"Cannot read network lab catalog: {exc}") from exc

    if data.get("schema_version") != 1 or not isinstance(data.get("labs"), list):
        raise RuntimeError("Unsupported or malformed lab catalog")

    ids: set[str] = set()
    for lab in data["labs"]:
        lab_id = lab.get("id")
        if not isinstance(lab_id, str) or not lab_id or lab_id in ids:
            raise RuntimeError(f"Invalid or duplicate lab ID: {lab_id!r}")
        ids.add(lab_id)
    return data


def get_lab(lab_id: str) -> dict[str, Any]:
    for lab in load_catalog()["labs"]:
        if lab["id"] == lab_id:
            return lab
    raise ValueError(f"Unknown lab ID: {lab_id}")


def compose_file_for(lab: dict[str, Any]) -> Path:
    relative = lab.get("compose_file")
    if not isinstance(relative, str) or not relative:
        raise ValueError(f"Lab has no Compose file: {lab['id']}")
    compose_file = (ROOT / relative).resolve()
    if not compose_file.is_relative_to(ROOT) or not compose_file.is_file():
        raise ValueError(f"Compose file is missing or outside the repository: {relative}")
    return compose_file


def preflight_reasons(lab: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    if lab.get("status") != "verified":
        reasons.append(f"catalog status is {lab.get('status')!r}; only verified labs may start")
    digest = str(lab.get("image_digest", ""))
    if not DIGEST_RE.fullmatch(digest):
        reasons.append("image_digest is not a pinned sha256 digest")
    image_ref = lab.get("image_ref")
    if not isinstance(image_ref, str) or not image_ref:
        reasons.append("image_ref is missing")
    elif DIGEST_RE.fullmatch(digest) and f"@{digest}" not in image_ref:
        reasons.append("image_ref does not contain the catalog-pinned digest")
    if lab.get("outbound_policy") != "blocked":
        reasons.append("target outbound policy must be blocked")
    if not str(lab.get("host_bind", "")).startswith("127.0.0.1:"):
        reasons.append("host_bind must use the loopback address")
    if lab.get("runtime") != "docker-compose":
        reasons.append(f"unsupported runtime: {lab.get('runtime')!r}")
    try:
        compose_file = compose_file_for(lab)
    except ValueError as exc:
        reasons.append(str(exc))
        return reasons

    compose = compose_file.read_text(encoding="utf-8")
    if image_ref and f"image: {image_ref}" not in compose:
        reasons.append("Compose image reference does not match catalog image_ref")
    if "127.0.0.1:" not in compose:
        reasons.append("Compose must publish host ports on 127.0.0.1 only")
    if "internal: true" not in compose:
        reasons.append("Compose must use an internal Docker network")
    if "docker.sock" in compose:
        reasons.append("Compose must not mount the host Docker Socket")
    if re.search(r"(?m)^\s*privileged:\s*true\s*$", compose):
        reasons.append("privileged containers are forbidden")
    if re.search(r"(?m)^\s*network_mode:\s*host\s*$", compose):
        reasons.append("host network mode is forbidden")
    if re.search(r"(?m)^\s*cap_add\s*:", compose):
        reasons.append("additional Linux capabilities require a separate security review")
    if re.search(r"(?m)^\s*devices\s*:", compose):
        reasons.append("host device mappings are forbidden")
    if "no-new-privileges:true" not in compose:
        reasons.append("no-new-privileges must be enabled")
    if "- ALL" not in compose:
        reasons.append("all Linux capabilities must be dropped")
    if "healthcheck:" not in compose:
        reasons.append("a container healthcheck is required")
    if re.search(r"(?m)^\s*-\s*[A-Za-z0-9._/-]+:[^:]+\s*$", compose):
        reasons.append("host bind mounts are not allowed in the first-party target profile")
    if re.search(r"(?m)^\s*image:\s+\S+:latest\s*$", compose):
        reasons.append("floating latest image tags are forbidden")
    return reasons


def build_command(lab: dict[str, Any], action: str) -> list[str]:
    if action not in ACTIONS:
        raise ValueError(f"Unsupported action: {action}")
    reasons = preflight_reasons(lab)
    if reasons:
        raise ValueError("; ".join(reasons))
    compose_file = compose_file_for(lab)
    return [
        "docker",
        "compose",
        "--project-directory",
        str(ROOT),
        "-f",
        str(compose_file),
        *ACTIONS[action],
    ]


def run_command(command: list[str], dry_run: bool = False) -> int:
    if dry_run:
        print("DRY RUN:", repr(command))
        return 0
    if shutil.which("docker") is None:
        print("Docker CLI was not found. Install Docker Desktop with the WSL2 backend.", file=sys.stderr)
        return 127
    try:
        result = subprocess.run(command, cwd=ROOT, check=False)
    except OSError as exc:
        print(f"Could not execute Docker Compose: {exc}", file=sys.stderr)
        return 127
    return result.returncode


def doctor() -> int:
    if shutil.which("docker") is None:
        print("Docker CLI: missing")
        return 1
    compose = subprocess.run(
        ["docker", "compose", "version"],
        cwd=ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    if compose.returncode != 0:
        print("Docker Compose v2: unavailable")
        return 1
    daemon = subprocess.run(
        ["docker", "info", "--format", "{{.ServerVersion}}"],
        cwd=ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    if daemon.returncode != 0:
        print("Docker daemon: unavailable")
        return 1
    print(f"Docker Compose: {compose.stdout.strip()}")
    print(f"Docker Engine: {daemon.stdout.strip()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ArmorLab-X local network lab runner")
    parser.add_argument("--dry-run", action="store_true", help="Print the command without executing it")
    parser.add_argument("--confirm", action="store_true", help="Confirm starting a vulnerable lab or deleting its volumes")
    sub = parser.add_subparsers(dest="action", required=True)

    sub.add_parser("list", help="List all catalog entries")
    sub.add_parser("doctor", help="Check Docker CLI, Compose and daemon")
    preflight_parser = sub.add_parser("preflight", help="Explain why a lab is or is not runnable")
    preflight_parser.add_argument("lab_id")
    for action in ACTIONS:
        action_parser = sub.add_parser(action, help=f"{action.capitalize()} one verified local lab")
        action_parser.add_argument("lab_id")

    args = parser.parse_args(argv)

    try:
        if args.action == "list":
            for lab in load_catalog()["labs"]:
                print(
                    f"{lab['id']:<24} {lab.get('status', 'unknown'):<18} "
                    f"{lab.get('license', 'unknown'):<12} {lab['name']}"
                )
            return 0

        if args.action == "doctor":
            return doctor()

        lab = get_lab(args.lab_id)
        if args.action == "preflight":
            reasons = preflight_reasons(lab)
            if reasons:
                print(f"BLOCKED: {lab['id']}")
                for reason in reasons:
                    print(f"- {reason}")
                return 1
            print(f"READY: {lab['id']}")
            return 0

        if args.action in {"start", "reset"} and not (args.confirm or args.dry_run):
            print(f"{args.action} requires explicit confirmation. Re-run with --confirm.", file=sys.stderr)
            return 2

        command = build_command(lab, args.action)
        return run_command(command, dry_run=args.dry_run)

    except (RuntimeError, ValueError) as exc:
        print(f"Network lab runner: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
