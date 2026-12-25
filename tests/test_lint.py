from changelog_keepachangelog_linter.lint import lint

GOOD = """# Changelog

## [Unreleased]

## [1.1.0] - 2026-02-01

### Added
- Thing.

## [1.0.0] - 2026-01-10

### Fixed
- Bug.

[Unreleased]: https://x.test/compare/v1.1.0...HEAD
[1.1.0]: https://x.test/compare/v1.0.0...v1.1.0
[1.0.0]: https://x.test/releases/tag/v1.0.0
"""


def rules(findings):
    return sorted(f.rule for f in findings)


def test_well_formed_changelog_has_no_findings():
    assert lint(GOOD) == []


def test_missing_unreleased_section_is_an_error():
    assert "missing-unreleased" in rules(lint(GOOD.replace("## [Unreleased]", "## Next")))


def test_version_heading_needs_semver_and_a_real_date():
    text = GOOD.replace("## [1.0.0] - 2026-01-10", "## [1.0] - 2026-01-10").replace("2026-02-01", "2026-13-01")
    assert rules(lint(text)).count("invalid-version") == 1
    assert rules(lint(text)).count("invalid-date") == 1


def test_missing_date_is_an_invalid_date():
    assert "invalid-date" in rules(lint(GOOD.replace("## [1.0.0] - 2026-01-10", "## [1.0.0]")))


def test_versions_must_be_newest_first_and_compared_numerically():
    text = GOOD.replace("## [1.1.0] - 2026-02-01", "## [1.9.0] - 2026-02-01").replace(
        "## [1.0.0] - 2026-01-10", "## [1.10.0] - 2026-01-10"
    )
    assert "version-order" in rules(lint(text))
    assert "version-order" not in rules(lint(GOOD))


def test_duplicate_version_headings_are_errors():
    text = GOOD.replace("## [1.0.0] - 2026-01-10", "## [1.1.0] - 2026-01-10")
    assert "duplicate-version" in rules(lint(text))


def test_unknown_change_type_is_an_error_only_under_a_version():
    assert "unknown-change-type" in rules(lint(GOOD.replace("### Fixed", "### Improved")))
    assert "unknown-change-type" not in rules(lint(GOOD.replace("## [Unreleased]", "## [Unreleased]\n\n### Misc")))


def test_missing_link_reference_is_a_warning():
    text = GOOD.replace("[1.0.0]: https://x.test/releases/tag/v1.0.0\n", "")
    found = [f for f in lint(text) if f.rule == "missing-link"]
    assert [f.severity for f in found] == ["warning"]


def test_latest_version_must_be_in_the_tag_list():
    assert "tag-mismatch" in rules(lint(GOOD, tags=["1.0.0"]))
    assert "tag-mismatch" not in rules(lint(GOOD, tags=["1.1.0", "1.0.0"]))


def test_tag_comparison_uses_semver_maximum_not_text_order():
    text = GOOD.replace("## [1.1.0] - 2026-02-01", "## [1.10.0] - 2026-02-01")
    assert "tag-mismatch" in rules(lint(text, tags=["1.9.0"]))
