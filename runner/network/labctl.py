#!/usr/bin/env python3
"""Allow-listed local Docker Compose runner for ArmorLab-X network labs.

This CLI deliberately accepts catalog IDs only. It does not accept arbitrary
Compose paths, Docker arguments, shell fragments, or remote targets.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "labs" / "catalog" / "network.json"

ACTIONS = {
    "start": ["up", "-d", "--pull", "missing"],
    "stop": ["down", "--remove-orphans"],
    "status": ["ps"],
    "reset": ["down", "--volumes", "--remove-orphans"],
}


def load_catalog() -> dict[str, Any]:
    try:
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read network lab catalog: {exc}") from exc

    if data.get("schema_version") != 1 or not isinstance(data.get("labs"), list):
        raise RuntimeError("Unsupported or malformed network lab catalog")

    ids: set[str] = set()
    for lab in data["labs"]:
        lab_id = lab.get("id")
        if not isinstance(lab_id, str) or not lab_id or lab_id in ids:
            raise RuntimeError(f"Invalid or duplicate lab ID: {lab_id!r}")
        ids.add(lab_id)
    return data


def get_lab(lab_id: str) -> dict[str, Any]:
    catalog = load_catalog()
    for lab in catalog["labs"]:
        if lab["id"] == lab_id:
            return lab
    raise ValueError(f"Unknown lab ID: {lab_id}")


def compose_file_for(lab: dict[str, Any]) -> Path:
    if not lab.get("enabled"):
        raise ValueError(f"Lab is disabled: {lab['id']}")
    if lab.get("runtime") != "docker-compose":
        raise ValueError(f"Lab runtime is not supported by this runner: {lab['id']}")

    relative = lab.get("compose_file")
    if not isinstance(relative, str) or not relative:
        raise ValueError(f"Lab has no Compose file: {lab['id']}")

    compose_file = (ROOT / relative).resolve()
    if not compose_file.is_relative_to(ROOT) or not compose_file.is_file():
        raise ValueError(f"Compose file is missing or outside the repository: {relative}")
    return compose_file


def build_command(lab: dict[str, Any], action: str) -> list[str]:
    if action not in ACTIONS:
        raise ValueError(f"Unsupported action: {action}")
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
        print("DRY RUN:", json.dumps(command, ensure_ascii=False))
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
    parser.add_argument("--dry-run", action="store_true", help="Print the allow-listed command without executing it")
    parser.add_argument("--confirm", action="store_true", help="Confirm starting a vulnerable lab or deleting its volumes")
    sub = parser.add_subparsers(dest="action", required=True)

    sub.add_parser("list", help="List available local labs")
    sub.add_parser("doctor", help="Check Docker CLI, Compose and daemon")
    for action in ACTIONS:
        action_parser = sub.add_parser(action, help=f"{action.capitalize()} one enabled local lab")
        action_parser.add_argument("lab_id")

    args = parser.parse_args(argv)

    try:
        if args.action == "list":
            for lab in load_catalog()["labs"]:
                state = "enabled" if lab.get("enabled") else "disabled"
                print(f"{lab['id']:<20} {state:<9} {lab.get('status', 'unknown'):<20} {lab['name']}")
            return 0

        if args.action == "doctor":
            return doctor()

        if args.action in {"start", "reset"} and not (args.confirm or args.dry_run):
            print(
                f"{args.action} requires explicit confirmation. Re-run with --confirm.",
                file=sys.stderr,
            )
            return 2

        lab = get_lab(args.lab_id)
        command = build_command(lab, args.action)
        if lab.get("runtime_acceptance", {}).get("smoke_tested") is not True:
            print(
                f"Notice: {lab['id']} has not passed a runtime smoke test on this host.",
                file=sys.stderr,
            )
        return run_command(command, dry_run=args.dry_run)

    except (RuntimeError, ValueError) as exc:
        print(f"Network lab runner: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
