# changelog-keepachangelog-linter

`changelog-keepachangelog-linter` is a standard-library Python CLI that checks a `CHANGELOG.md` against the [Keep a Changelog](https://keepachangelog.com) conventions. It checks for an `[Unreleased]` section, that each version heading is a `MAJOR.MINOR.PATCH` version with a real calendar date, that versions are listed newest first (compared numerically, so 1.10.0 is newer than 1.9.0), that change-type sections use the allowed names, and that each version has a link reference definition. With an exported list of Git tags, it also checks that the latest version has a tag.

## Safe Public Boundary

Reads a local checkout or exported files only. The tool never posts, closes, labels, or changes anything on a hosting platform, and it makes no network requests. It does not run Git; export tags with `git tag > tags.txt` if you want the tag check.

## Install

```bash
pip install .
# or, for development
pip install -e ".[dev]"
```

Requires Python 3.11+. No runtime dependencies. (The plan named the `packaging` library; the version comparison here needs only the major, minor, and patch numbers, so it is parsed with a regular expression.)

## Usage

```bash
changelog-keepachangelog-linter CHANGELOG.md [--tags TAGS.txt] [--format md|json] [--out FILE] [--fail-on error|warning|never]
```

```bash
git tag > tags.txt
changelog-keepachangelog-linter CHANGELOG.md --tags tags.txt
```

Run from source without installing:

```bash
PYTHONPATH=src python -m changelog_keepachangelog_linter examples/CHANGELOG.md --tags examples/tags.txt
```

## Rules

| Rule | Severity | Flags |
| --- | --- | --- |
| `missing-unreleased` | error | No `## [Unreleased]` heading. |
| `invalid-version` | error | A version heading that is not `MAJOR.MINOR.PATCH` (an optional pre-release suffix is allowed). |
| `invalid-date` | error | A version without a date, or a date that is not a real `YYYY-MM-DD` calendar date (for example `2026-02-30`). |
| `duplicate-version` | error | The same version heading twice. |
| `version-order` | error | A version listed after an older one. |
| `unknown-change-type` | error | A `###` heading under a version that is not Added, Changed, Deprecated, Removed, Fixed, or Security. |
| `missing-link` | warning | A version with no `[version]: url` link reference definition. |
| `tag-mismatch` | warning | With `--tags`, the highest version in the changelog has no matching tag (a leading `v` is ignored). |

Pre-release versions are checked for format but are ordered by their MAJOR.MINOR.PATCH numbers only.

## Output

- `--format md` writes whether tags were compared and a findings table with line numbers.
- `--format json` writes `changelog`, `tags_checked`, and `findings`.

## Exit Codes

| Code | Meaning |
| --- | --- |
| 0 | No finding at or above `--fail-on` (default `error`). |
| 1 | At least one finding at or above `--fail-on`. |
| 2 | The changelog or tag file could not be read. |

## Non-goals

- Running Git or reading history. Export tags first.
- Checking that the changelog's content matches the commits.
- Checking the release notes beyond the structure above.
- Editing the changelog.

## Development

```bash
pip install -e ".[dev]"
pytest -q
ruff check src tests
```

See [validation.md](validation.md) for the executed evidence and [issues.md](issues.md) for known defects.
