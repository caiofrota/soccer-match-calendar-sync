import os
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def built_cli():
    artifact = ROOT / "dist" / "soccer-match-calendar-sync.pyz"
    if not artifact.is_file():
        pytest.fail(
            "Build the CLI first with npm run build, or run the complete suite with npm test."
        )
    return artifact


def run_cli(artifact, arguments, cwd):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("GOOGLE_CREDENTIALS_FILE", None)
    return subprocess.run(
        [sys.executable, str(artifact), *arguments],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


def test_build_contains_only_runtime_code(built_cli):
    with ZipFile(built_cli) as archive:
        assert set(archive.namelist()) == {
            "__main__.py",
            "match_sync.py",
            "sportscore_client.py",
            "targets.json",
        }


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        (["--help"], "SportScore soccer calendar sync"),
        (["ics", "--help"], "--output"),
        (["gcalendar", "--help"], "--calendar-id"),
        (["sync-all", "--help"], "--dry-run"),
    ],
)
def test_built_cli_help_runs_outside_the_checkout(built_cli, tmp_path, arguments, expected):
    result = run_cli(built_cli, arguments, tmp_path)

    assert result.returncode == 0, result.stderr
    assert expected in result.stdout


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["ics", "--target-type", "team"],
        ["ics", "--target-type", "unknown", "--slug", "ceara"],
        ["gcalendar", "--target-type", "team", "--slug", "ceara"],
    ],
)
def test_built_cli_rejects_incomplete_or_invalid_commands(built_cli, tmp_path, arguments):
    result = run_cli(built_cli, arguments, tmp_path)

    assert result.returncode == 2
    assert "error:" in result.stderr
    assert not list(tmp_path.iterdir())


def test_built_cli_requires_credentials_before_google_access(built_cli, tmp_path):
    result = run_cli(
        built_cli,
        [
            "gcalendar",
            "--target-type",
            "team",
            "--slug",
            "ceara",
            "--calendar-id",
            "fixture@example.invalid",
        ],
        tmp_path,
    )

    assert result.returncode != 0
    assert "Credentials file 'credentials.json' not found" in result.stderr
    assert not list(tmp_path.iterdir())


def test_built_cli_sync_all_reports_every_target_without_credentials(built_cli, tmp_path):
    result = run_cli(built_cli, ["sync-all"], tmp_path)

    assert result.returncode == 1
    assert "total=9 succeeded=0 failed=9" in result.stdout
    assert "Credentials file 'credentials.json' not found" in result.stdout
    assert not list(tmp_path.iterdir())
