"""Keep a Changelog checks: headings, SemVer order, ISO dates, change types, and link references. Standard library only."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from itertools import pairwise

ALLOWED_TYPES = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")
VERSION_HEADING = re.compile(r"^## \[(?P<v>[^\]]+)\](?: - (?P<d>\S+))?\s*$")
UNRELEASED = re.compile(r"^## \[Unreleased\]\s*$")
TYPE_HEADING = re.compile(r"^### (?P<t>.+?)\s*$")
LINK_DEF = re.compile(r"^\[(?P<v>[^\]]+)\]:\s*\S+", re.MULTILINE)
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-[0-9A-Za-z.-]+)?$")
SEVERITY = {
    "missing-unreleased": "error",
    "invalid-version": "error",
    "invalid-date": "error",
    "duplicate-version": "error",
    "version-order": "error",
    "unknown-change-type": "error",
    "missing-link": "warning",
    "tag-mismatch": "warning",
}


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: str
    line: int
    message: str


def _semver_key(version: str) -> tuple[int, int, int] | None:
    m = SEMVER.match(version)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def lint(text: str, tags: list[str] | None = None) -> list[Finding]:
    findings: list[Finding] = []

    def add(rule: str, line: int, message: str) -> None:
        findings.append(Finding(rule, SEVERITY[rule], line, message))

    lines = text.splitlines()
    versions: list[tuple[str, int]] = []
    has_unreleased = False
    current_version_line: int | None = None
    for number, line in enumerate(lines, start=1):
        if UNRELEASED.match(line):
            has_unreleased = True
            current_version_line = None
            continue
        m = VERSION_HEADING.match(line)
        if m:
            version, day = m.group("v"), m.group("d")
            current_version_line = number
            if _semver_key(version) is None:
                add("invalid-version", number, f'"{version}" is not a MAJOR.MINOR.PATCH version.')
            if day is None:
                add("invalid-date", number, f"Version {version} has no date; use `- YYYY-MM-DD`.")
            else:
                try:
                    date.fromisoformat(day)
                except ValueError:
                    add("invalid-date", number, f'"{day}" is not a valid YYYY-MM-DD date.')
            versions.append((version, number))
            continue
        t = TYPE_HEADING.match(line)
        if t and current_version_line is not None and t.group("t") not in ALLOWED_TYPES:
            add("unknown-change-type", number, f'"{t.group("t")}" is not an allowed change type.')

    if not has_unreleased:
        add("missing-unreleased", 1, "No `## [Unreleased]` section.")

    seen: dict[str, int] = {}
    for version, number in versions:
        if version in seen:
            add("duplicate-version", number, f"Version {version} is listed again (first at line {seen[version]}).")
        seen.setdefault(version, number)

    keyed = [(v, n, _semver_key(v)) for v, n in versions if _semver_key(v) is not None]
    for (prev_v, _, prev_k), (v, n, k) in pairwise(keyed):
        if k > prev_k:
            add("version-order", n, f"Version {v} appears after {prev_v}; versions must be newest first.")

    defined = set(LINK_DEF.findall(text))
    for version, number in versions:
        if version not in defined:
            add("missing-link", number, f"No link reference definition for [{version}].")

    if tags is not None and keyed:
        latest = max(keyed, key=lambda item: item[2])[0]
        if latest not in tags:
            add("tag-mismatch", 1, f"Latest changelog version {latest} has no matching tag in the tag list.")
    return sorted(findings, key=lambda f: (f.line, f.rule))
