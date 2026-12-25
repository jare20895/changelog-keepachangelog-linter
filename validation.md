# Validation

Run from the project folder on Linux with Python 3.12. Tests and lint ran in a virtualenv with `pip install -e ".[dev]"`. CLI checks ran from a separate fresh virtualenv with a non-editable `pip install .`. The example changelog is hand-written to exercise each rule.

## Commands Run

```bash
pytest -q
ruff check src tests
ruff format --check src tests

changelog-keepachangelog-linter examples/CHANGELOG.md --tags examples/tags.txt --fail-on never
changelog-keepachangelog-linter examples/CHANGELOG.md --tags examples/tags.txt             # exit code checked
changelog-keepachangelog-linter examples/clean-CHANGELOG.md --fail-on warning             # exit code checked
changelog-keepachangelog-linter <scratch>/nope.md                                         # exit code checked
changelog-keepachangelog-linter --version
```

## Input Used

- `examples/CHANGELOG.md`: an `[Unreleased]` section; `1.2.0` (2026-09-14), `1.10.0` (2026-07-01) listed after `1.2.0`, `1.1.0` with date `2026-02-30`, and `1.0.0` (2025-12-01). A `### Improved` heading under `1.2.0`. Link definitions for Unreleased, 1.2.0, 1.10.0, and 1.1.0 (1.0.0 has none).
- `examples/tags.txt`: `v1.0.0`, `v1.1.0`, `v1.10.0`, `v1.2.0`.
- `examples/clean-CHANGELOG.md`: one version with a date, the Unreleased section, and both link definitions.

## Output Produced

### Tests and lint

- `pytest -q`: `14 passed in 0.02s`
- `ruff check src tests`: `All checks passed!`
- `ruff format --check src tests`: formatted before the final check.

### Report (`examples/CHANGELOG.md`, tags compared)

| Severity | Line | Rule | Message |
| --- | --- | --- | --- |
| error | 15 | `unknown-change-type` | "Improved" is not an allowed change type. |
| error | 18 | `version-order` | Version 1.10.0 appears after 1.2.0; versions must be newest first. |
| error | 23 | `invalid-date` | "2026-02-30" is not a valid YYYY-MM-DD date. |
| warning | 28 | `missing-link` | No link reference definition for [1.0.0]. |

Checked by hand:
- Line 15 is the `### Improved` heading under 1.2.0, which is not an allowed type.
- 1.10.0 is numerically newer than 1.2.0, so it must come first. The fixture lists it second, which is a version-order error.
- 2026-02-30 does not exist in the calendar, so it is an invalid date.
- 1.0.0 has no link definition, so it is a warning.
- The tag check passes. The highest version by SemVer is 1.10.0, and `v1.10.0` is in the tag list. A text sort would have picked 1.2.0 as the latest version and checked that instead, which is why the comparison is numeric.

### Clean example

No findings. Tags were not compared.

### Exit codes (clean install)

| Command | Exit |
| --- | --- |
| `CHANGELOG.md --tags tags.txt` (default) | 1 (errors) |
| `CHANGELOG.md --tags tags.txt --fail-on never` | 0 |
| `clean-CHANGELOG.md --fail-on warning` | 0 |
| `<scratch>/nope.md` | 2, with the file error on stderr |

## Why This Demonstrates Correct Behavior

- Each seeded defect is reported once with its line, and the correct version headings are not flagged.
- The version-order rule compares numbers, which the 1.10.0 case shows.
- The tag check uses the same numeric ordering, so the highest version is found correctly.

## Not Verified

- Changelogs from real projects with pre-release versions (see `issues.md`).
- Git tag history beyond the exported list.
