#!/usr/bin/env python3
"""Validate the machine-readable LicenseLab curriculum using only stdlib."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM = ROOT / "curriculum" / "licenselab" / "levels.toml"


def main() -> int:
    try:
        data = tomllib.loads(CURRICULUM.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        print(f"LicenseLab curriculum: FAILED ({error})")
        return 1

    levels = data.get("levels")
    if not isinstance(levels, list) or not levels:
        print("LicenseLab curriculum: FAILED (no levels found)")
        return 1

    errors: list[str] = []
    by_id: dict[str, dict] = {}
    required = {"id", "title", "platform", "difficulty", "prerequisites", "status", "objective", "acceptance", "evidence"}

    for index, level in enumerate(levels, start=1):
        missing = required - level.keys()
        if missing:
            errors.append(f"level {index} missing fields: {', '.join(sorted(missing))}")
            continue
        level_id = level["id"]
        if level_id in by_id:
            errors.append(f"duplicate level id: {level_id}")
        by_id[level_id] = level
        if level["status"] not in {"planned", "implemented", "verified"}:
            errors.append(f"{level_id}: invalid status {level['status']!r}")
        if not isinstance(level["difficulty"], int) or not 1 <= level["difficulty"] <= 5:
            errors.append(f"{level_id}: difficulty must be an integer from 1 to 5")
        if not level["platform"] or not all(p in {"android", "windows", "server"} for p in level["platform"]):
            errors.append(f"{level_id}: invalid platform list")
        if not level["acceptance"] or not level["evidence"]:
            errors.append(f"{level_id}: acceptance and evidence must not be empty")

    for level_id, level in by_id.items():
        for prerequisite in level["prerequisites"]:
            if prerequisite not in by_id:
                errors.append(f"{level_id}: unknown prerequisite {prerequisite}")
            if prerequisite == level_id:
                errors.append(f"{level_id}: cannot depend on itself")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(level_id: str) -> None:
        if level_id in visiting:
            errors.append(f"curriculum dependency cycle detected at {level_id}")
            return
        if level_id in visited or level_id not in by_id:
            return
        visiting.add(level_id)
        for prerequisite in by_id[level_id]["prerequisites"]:
            visit(prerequisite)
        visiting.remove(level_id)
        visited.add(level_id)

    for level_id in by_id:
        visit(level_id)

    if errors:
        print("LicenseLab curriculum: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"LicenseLab curriculum: OK ({len(levels)} levels, "
        f"{sum(level['status'] == 'implemented' for level in levels)} implemented)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
