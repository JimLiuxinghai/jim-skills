#!/usr/bin/env python3

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REFERENCE_RE = re.compile(r"\b(?:scripts|references|agents)/[A-Za-z0-9._/-]+")


@dataclass
class ValidationResult:
    skill_dir: Path
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []

    if not text.startswith("---\n"):
        return {}, ["SKILL.md must start with YAML frontmatter"]

    lines = text.splitlines()
    closing_index = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            closing_index = index
            break

    if closing_index is None:
        return {}, ["SKILL.md frontmatter is not closed with ---"]

    frontmatter: dict[str, str] = {}
    for raw_line in lines[1:closing_index]:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            errors.append(f"Invalid frontmatter line: {raw_line}")
            continue
        key, value = line.split(":", 1)
        frontmatter[key.strip()] = value.strip().strip("\"'")

    return frontmatter, errors


def extract_relative_references(text: str) -> set[str]:
    refs: set[str] = set()
    for match in REFERENCE_RE.findall(text):
        refs.add(match.rstrip("`'\"),.;:"))
    return refs


def validate_agent_yaml(agent_path: Path) -> list[str]:
    errors: list[str] = []
    if not agent_path.exists():
        return [f"Missing required file: {agent_path.relative_to(ROOT)}"]

    text = agent_path.read_text(encoding="utf-8")
    required_tokens = (
        "interface:",
        "display_name:",
        "short_description:",
        "default_prompt:",
    )
    for token in required_tokens:
        if token not in text:
            errors.append(
                f"{agent_path.relative_to(ROOT)} is missing required token `{token}`"
            )
    return errors


def validate_skill(skill_dir: Path) -> ValidationResult:
    result = ValidationResult(skill_dir=skill_dir)

    if not NAME_RE.fullmatch(skill_dir.name):
        result.errors.append(
            "Skill directory name must be kebab-case lowercase "
            f"(got `{skill_dir.name}`)"
        )

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        result.errors.append(f"Missing required file: {skill_md.relative_to(ROOT)}")
        return result

    text = skill_md.read_text(encoding="utf-8")
    frontmatter, frontmatter_errors = parse_frontmatter(text)
    result.errors.extend(frontmatter_errors)

    name = frontmatter.get("name")
    description = frontmatter.get("description")

    if not name:
        result.errors.append(f"{skill_md.relative_to(ROOT)} missing `name` in frontmatter")
    elif name != skill_dir.name:
        result.errors.append(
            f"{skill_md.relative_to(ROOT)} frontmatter name `{name}` "
            f"does not match directory `{skill_dir.name}`"
        )

    if not description:
        result.errors.append(
            f"{skill_md.relative_to(ROOT)} missing `description` in frontmatter"
        )

    for heading in ("## Overview", "## Quick Start", "## Resources"):
        if heading not in text:
            result.warnings.append(
                f"{skill_md.relative_to(ROOT)} is missing recommended section `{heading}`"
            )

    for ref in sorted(extract_relative_references(text)):
        ref_path = skill_dir / ref
        if not ref_path.exists():
            result.errors.append(
                f"{skill_md.relative_to(ROOT)} references missing path `{ref}`"
            )

    result.errors.extend(validate_agent_yaml(skill_dir / "agents" / "openai.yaml"))

    return result


def main() -> int:
    if not SKILLS_DIR.exists():
        print(f"Missing skills directory: {SKILLS_DIR}", file=sys.stderr)
        return 1

    skill_dirs = sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir())
    if not skill_dirs:
        print("No skill directories found.")
        return 1

    results = [validate_skill(skill_dir) for skill_dir in skill_dirs]
    total_errors = sum(len(result.errors) for result in results)
    total_warnings = sum(len(result.warnings) for result in results)

    for result in results:
        rel_dir = result.skill_dir.relative_to(ROOT)
        status = "OK" if result.ok else "FAIL"
        print(f"[{status}] {rel_dir}")
        for error in result.errors:
            print(f"  error: {error}")
        for warning in result.warnings:
            print(f"  warning: {warning}")

    print()
    print(
        "Validated "
        f"{len(results)} skill(s): {len(results) - sum(not r.ok for r in results)} passed, "
        f"{sum(not r.ok for r in results)} failed, {total_warnings} warning(s)."
    )

    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
