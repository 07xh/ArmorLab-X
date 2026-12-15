#!/usr/bin/env python3
"""Validate the repository's initial, source-free scaffold.

This check intentionally uses only the Python standard library so it can run
locally and in a minimal CI job without installing project dependencies.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = (
    "README.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    ".gitignore",
    "docs/ARCHITECTURE.md",
    "docs/UPSTREAMS.md",
    "docs/ROADMAP.md",
    "docs/BUILD-PLAN.md",
    "docs/AUDIT-2026-12-15.md",
    "docs/REPOSITORY-SETUP.md",
    "docs/decisions/0001-foundation.md",
    "curriculum/README.md",
    "curriculum/licenselab/README.md",
    "curriculum/licenselab/levels.toml",
    "scripts/check_curriculum.py",
    "evidence/templates/finding.md",
    "apps/android/license-lab/README.md",
    "apps/windows/license-lab/README.md",
    "server/license-lab/README.md",
    "runner/android/README.md",
    "runner/windows/README.md",
    "third_party/README.md",
)

REQUIRED_GITIGNORE_ENTRIES = (
    ".env",
    "secrets/",
    "*.keystore",
    "*.jks",
    "*.p12",
    "*.pfx",
)


def main() -> int:
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")

    gitignore_path = ROOT / ".gitignore"
    if gitignore_path.is_file():
        gitignore = gitignore_path.read_text(encoding="utf-8")
        for entry in REQUIRED_GITIGNORE_ENTRIES:
            if entry not in gitignore:
                errors.append(f".gitignore is missing secret/build exclusion: {entry}")

    notices_path = ROOT / "THIRD_PARTY_NOTICES.md"
    if notices_path.is_file():
        notices = notices_path.read_text(encoding="utf-8")
        for marker in ("OWASP MAS Crackmes", "MASDojo", "N4TIVE", "CC BY-NC 4.0"):
            if marker not in notices:
                errors.append(f"third-party notices missing expected entry: {marker}")

    third_party_dir = ROOT / "third_party"
    if third_party_dir.is_dir():
        unexpected = [
            p.relative_to(ROOT).as_posix()
            for p in third_party_dir.rglob("*")
            if p.is_file() and p.name != "README.md"
        ]
        if unexpected:
            errors.append(
                "unreviewed files found under third_party/: " + ", ".join(sorted(unexpected))
            )

    if errors:
        print("ArmorLab X scaffold validation: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"ArmorLab X scaffold validation: OK ({len(REQUIRED_FILES)} required files)")
    print("No vendored third-party source detected in third_party/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
