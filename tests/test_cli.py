import json

from changelog_keepachangelog_linter.cli import main


def test_example_reports_expected_rules(examples, capsys):
    assert (
        main(
            [
                str(examples / "CHANGELOG.md"),
                "--tags",
                str(examples / "tags.txt"),
                "--format",
                "json",
                "--fail-on",
                "never",
            ]
        )
        == 0
    )
    got = sorted(f["rule"] for f in json.loads(capsys.readouterr().out)["findings"])
    assert got == ["invalid-date", "missing-link", "unknown-change-type", "version-order"]


def test_clean_example_passes_and_errors_fail(examples, capsys):
    assert main([str(examples / "clean-CHANGELOG.md")]) == 0
    assert main([str(examples / "CHANGELOG.md")]) == 1
    capsys.readouterr()


def test_missing_file_exits_two(tmp_path, capsys):
    assert main([str(tmp_path / "nope.md")]) == 2


def test_output_is_deterministic(examples, tmp_path):
    first, second = tmp_path / "a.md", tmp_path / "b.md"
    args = [str(examples / "CHANGELOG.md"), "--tags", str(examples / "tags.txt"), "--fail-on", "never"]
    main(args + ["--out", str(first)])
    main(args + ["--out", str(second)])
    assert first.read_text() == second.read_text()
