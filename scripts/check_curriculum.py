#!/usr/bin/env python3
"""Validate LicenseLab metadata and the repository's real chapter files."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM = ROOT / "curriculum" / "licenselab" / "levels.toml"
LICENSE_CHAPTERS = ROOT / "curriculum" / "licenselab" / "chapters"
MASDOJO_MODULES = ROOT / "curriculum" / "masdojo" / "modules"
EXPECTED_MASDOJO_MODULES = (
    "01-environment-and-apk.md",
    "02-static-analysis-and-strings.md",
    "03-frida-runtime.md",
    "04-rasp-and-integrity.md",
    "05-local-storage-and-secrets.md",
    "06-cryptography-and-key-recovery.md",
    "07-android-components-and-permissions.md",
    "08-network-and-certificate-validation.md",
    "09-backend-api-and-authentication.md",
    "10-privacy-and-third-party-sdks.md",
    "11-integrated-challenge.md",
)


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
    required = {
        "id", "title", "platform", "difficulty", "prerequisites",
        "status", "objective", "acceptance", "evidence",
    }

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
        if not level["platform"] or not all(
            platform in {"android", "windows", "server"} for platform in level["platform"]
        ):
            errors.append(f"{level_id}: invalid platform list")
        if not level["acceptance"] or not level["evidence"]:
            errors.append(f"{level_id}: acceptance and evidence must not be empty")

        chapter_files = list(LICENSE_CHAPTERS.glob(f"{level_id}-*.md"))
        if len(chapter_files) != 1:
            errors.append(
                f"{level_id}: expected exactly one chapter markdown file, found {len(chapter_files)}"
            )
        else:
            chapter = chapter_files[0].read_text(encoding="utf-8")
            for heading in ("## 操作步骤", "## 本章验收", "## 需要保存的证据"):
                if heading not in chapter:
                    errors.append(f"{level_id}: chapter is missing section {heading}")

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

    missing_modules = [
        name for name in EXPECTED_MASDOJO_MODULES
        if not (MASDOJO_MODULES / name).is_file()
    ]
    if missing_modules:
        errors.append("missing MASDojo chapter files: " + ", ".join(missing_modules))
    else:
        task_count = 0
        for name in EXPECTED_MASDOJO_MODULES:
            content = (MASDOJO_MODULES / name).read_text(encoding="utf-8")
            task_count += len(re.findall(r"^#### \d{2}\. ", content, re.MULTILINE))
        if task_count != 30:
            errors.append(f"expected 30 MASDojo task headings across 11 chapters, found {task_count}")

    if errors:
        print("Curriculum validation: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"Curriculum validation: OK ({len(levels)} LicenseLab chapters, "
        f"{len(EXPECTED_MASDOJO_MODULES)} MASDojo chapters / 30 tasks)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
