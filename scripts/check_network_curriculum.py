#!/usr/bin/env python3
"""Validate NetworkLab chapter files, metadata and prerequisite graph."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM = ROOT / "curriculum" / "network"
CHAPTERS = CURRICULUM / "chapters"
REQUIRED_HEADINGS = (
    "## 学习目标",
    "## 操作步骤",
    "## 本章验收",
    "## 需要保存的证据",
)


def main() -> int:
    try:
        data = tomllib.loads((CURRICULUM / "levels.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(f"NetworkLab curriculum: FAILED ({exc})")
        return 1

    levels = data.get("levels")
    if data.get("schema_version") != 1 or not isinstance(levels, list) or len(levels) != 10:
        print("NetworkLab curriculum: FAILED (expected schema v1 and 10 levels)")
        return 1

    errors: list[str] = []
    by_id: dict[str, dict] = {}
    required_fields = {
        "id", "title", "platform", "difficulty", "prerequisites",
        "status", "objective", "acceptance", "evidence",
    }

    for index, level in enumerate(levels, start=1):
        missing = required_fields - level.keys()
        if missing:
            errors.append(f"level {index} missing fields: {', '.join(sorted(missing))}")
            continue
        level_id = level["id"]
        if level_id in by_id:
            errors.append(f"duplicate level ID: {level_id}")
        by_id[level_id] = level
        if not re.fullmatch(r"NP-\d{2}", str(level_id)):
            errors.append(f"invalid level ID: {level_id!r}")
        if level["status"] not in {"planned", "implemented", "verified"}:
            errors.append(f"{level_id}: invalid status {level['status']!r}")
        if not isinstance(level["difficulty"], int) or not 1 <= level["difficulty"] <= 5:
            errors.append(f"{level_id}: difficulty must be 1..5")
        if not level["objective"] or not level["acceptance"] or not level["evidence"]:
            errors.append(f"{level_id}: objective, acceptance and evidence must not be empty")

        matches = list(CHAPTERS.glob(f"{level_id}-*.md"))
        if len(matches) != 1:
            errors.append(f"{level_id}: expected one chapter file, found {len(matches)}")
        else:
            chapter = matches[0].read_text(encoding="utf-8")
            for heading in REQUIRED_HEADINGS:
                if heading not in chapter:
                    errors.append(f"{level_id}: missing section {heading}")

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
            errors.append(f"prerequisite cycle detected at {level_id}")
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
        print("NetworkLab curriculum validation: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print("NetworkLab curriculum validation: OK (10 chapters, prerequisite graph valid)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
