"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from . import __version__
from .lint import lint

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_INVALID = 2
SEVERITY_RANK = {"warning": 1, "error": 2}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="changelog-keepachangelog-linter",
        description="Lint a CHANGELOG.md against the Keep a Changelog structure, SemVer order, dates, and link references.",
    )
    parser.add_argument("changelog", type=Path, help="CHANGELOG.md")
    parser.add_argument(
        "--tags", type=Path, help="exported list of Git tags, one per line, to compare with the latest version"
    )
    parser.add_argument("--format", choices=("md", "json"), default="md")
    parser.add_argument("--out", type=Path, help="write the report to a file instead of stdout")
    parser.add_argument("--fail-on", choices=("error", "warning", "never"), default="error")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        text = args.changelog.read_text(encoding="utf-8")
        tags = None
        if args.tags is not None:
            tags = [
                t.strip().removeprefix("v") for t in args.tags.read_text(encoding="utf-8").splitlines() if t.strip()
            ]
    except (OSError, UnicodeDecodeError) as exc:
        print(f"changelog-keepachangelog-linter: {exc}", file=sys.stderr)
        return EXIT_INVALID
    findings = lint(text, tags)

    if args.format == "json":
        payload = {
            "tool": "changelog-keepachangelog-linter",
            "version": __version__,
            "changelog": args.changelog.as_posix(),
            "tags_checked": args.tags is not None,
            "findings": [asdict(f) for f in findings],
        }
        report = json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    else:
        lines = [
            "# Changelog Lint Report",
            "",
            f"- Changelog: `{args.changelog.as_posix()}`",
            f"- Tags compared: {'yes' if args.tags is not None else 'no'}",
            "",
        ]
        if findings:
            lines += ["| Severity | Line | Rule | Message |", "| --- | --- | --- | --- |"]
            lines += [f"| {f.severity} | {f.line} | `{f.rule}` | {f.message} |" for f in findings]
        else:
            lines.append("No findings.")
        lines += [
            "",
            "_Reads a local checkout or exported files only; never posts, closes, labels, or changes anything on a hosting platform._",
            "",
        ]
        report = "\n".join(lines)
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    else:
        sys.stdout.write(report)
    if args.fail_on != "never" and any(SEVERITY_RANK[f.severity] >= SEVERITY_RANK[args.fail_on] for f in findings):
        return EXIT_FINDINGS
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
