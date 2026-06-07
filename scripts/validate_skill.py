#!/usr/bin/env python3
"""Validate a single skill package."""

from __future__ import annotations

import json
import re
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
NAME_RE = re.compile(r"^name:\s*([A-Za-z0-9_.-]+)\s*$", re.MULTILINE)
DESCRIPTION_RE = re.compile(r"^description:\s*(?:\||>|.+)", re.MULTILINE)
ABSOLUTE_PATH_RE = re.compile(r"[A-Za-z]:\\\\")


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    expected_name = root.name
    required = ["SKILL.md", "manifest.json", "references/sources.json", "references/distillation.md"]
    for rel in required:
        if not (root / rel).exists():
            fail(f"missing required file: {rel}")

    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(skill_text)
    if not match:
        fail("SKILL.md is missing YAML frontmatter")
    frontmatter = match.group(1)
    name_match = NAME_RE.search(frontmatter)
    if not name_match:
        fail("SKILL.md frontmatter missing name")
    skill_name = name_match.group(1)
    if skill_name != expected_name:
        fail(f"SKILL.md name must be {expected_name!r}, got {skill_name!r}")
    if not DESCRIPTION_RE.search(frontmatter):
        fail("SKILL.md frontmatter missing description")

    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("name") != expected_name:
        fail(f"manifest.json name must be {expected_name!r}")

    for path in root.glob("references/**/*.json"):
        json.loads(path.read_text(encoding="utf-8"))

    leaked_paths = []
    for path in root.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if ABSOLUTE_PATH_RE.search(text):
                leaked_paths.append(str(path.relative_to(root)).replace("\\", "/"))
    if leaked_paths:
        fail("local absolute paths found in: " + ", ".join(leaked_paths))

    print(f"Checked {expected_name} at {root}")
    print("Errors: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
