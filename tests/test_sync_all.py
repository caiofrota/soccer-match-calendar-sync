"""Exercise sync-all with a local provider and no Google Calendar access."""

import json
from pathlib import Path
from threading import Barrier, Lock
from unittest.mock import Mock
from urllib.parse import quote

import pytest

import match_sync
from sportscore_client import SportScoreProvider

ROOT = Path(__file__).resolve().parents[1]


def entry(name="ceara", **overrides):
    return {
        "name": name,
        "type": "team",
        "slug": name,
        "calendar_id": f"{name}@group.calendar.google.com",
        **overrides,
    }


def targets(*names):
    return match_sync.parse_targets(json.dumps([entry(name) for name in names]))


@pytest.fixture
def google_access(monkeypatch):
    monkeypatch.delenv("GOOGLE_CREDENTIALS_FILE", raising=False)
    service = Mock(side_effect=AssertionError("Google Calendar must not be accessed"))
    monkeypatch.setattr(match_sync, "get_calendar_service", service)
    return service


def test_versioned_targets_are_valid_and_match_the_public_links():
    loaded = match_sync.load_targets()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert len(loaded) == 9
    for item in loaded:
        assert f"cid={quote(item.calendar_id, safe='')})" in readme
        assert f"`{item.target.slug}`" in readme


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ({}, "non-empty list"),
        ([], "non-empty list"),
        (["ceara"], "must have exactly"),
        ([{"name": "ceara"}], "must have exactly"),
        ([entry(extra="value")], "must have exactly"),
        ([entry(slug=10)], "only text"),
        ([entry(name="../ceara")], "invalid name"),
        ([entry(slug="")], "invalid slug"),
        ([entry(type="league")], "invalid type"),
        ([entry(calendar_id="")], "invalid calendar_id"),
        ([entry(), entry(slug="b", calendar_id="b@group.calendar.google.com")], "duplicate name"),
        ([entry(), entry("b", slug="ceara")], "duplicate type and slug"),
        ([entry(), entry("b", calendar_id=entry()["calendar_id"])], "duplicate calendar_id"),
    ],
)
def test_invalid_targets_are_rejected(content, message):
    with pytest.raises(ValueError, match=message):
        match_sync.parse_targets(json.dumps(content))


def test_partial_failure_processes_every_target_and_exits_with_an_error(monkeypatch, capsys):
    synced = []

    def sync(target, calendar_id):
        synced.append((target.slug, calendar_id))
        if target.slug == "first":
            raise RuntimeError("Provider\nunavailable")

    monkeypatch.setattr(match_sync, "load_targets", lambda: targets("first", "second", "third"))
    monkeypatch.setattr(match_sync, "sync_to_google_calendar", sync)

    with pytest.raises(SystemExit) as exit_info:
        match_sync.main(["sync-all"])

    assert exit_info.value.code == 1
    assert sorted(synced) == [
        (name, f"{name}@group.calendar.google.com") for name in ("first", "second", "third")
    ]
    output = capsys.readouterr().out
    assert "[SUMMARY] first: FAILED — RuntimeError: Provider unavailable\n" in output
    assert "[SUMMARY] second: ok\n[SUMMARY] third: ok\n" in output
    assert "total=3 succeeded=2 failed=1" in output


def test_success_returns_normally(monkeypatch, capsys):
    monkeypatch.setattr(match_sync, "load_targets", lambda: targets("first", "second"))
    monkeypatch.setattr(match_sync, "sync_to_google_calendar", Mock())

    match_sync.main(["sync-all"])

    assert "total=2 succeeded=2 failed=0" in capsys.readouterr().out


def test_at_most_two_targets_run_at_the_same_time(monkeypatch):
    lock = Lock()
    pair = Barrier(2, timeout=5)
    running = peak = 0

    def sync(_target, _calendar_id):
        nonlocal running, peak
        with lock:
            running += 1
            peak = max(peak, running)
        pair.wait()
        with lock:
            running -= 1

    monkeypatch.setattr(match_sync, "sync_to_google_calendar", sync)

    assert match_sync.sync_all(targets("a", "b", "c", "d"))
    assert peak == 2


@pytest.mark.parametrize("missing", [False, True])
def test_dry_run_uses_the_provider_without_credentials(
    monkeypatch, sportscore_server, google_access, tmp_path, capsys, missing
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(match_sync.tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(match_sync, "load_targets", lambda: targets("ceara", "fortaleza"))
    monkeypatch.setattr(
        match_sync,
        "SportScoreProvider",
        lambda: SportScoreProvider(base_url=sportscore_server.url, retries=0, timeout=2),
    )
    generated = {}
    generate = match_sync.generate_ics

    def capture(target, output_file):
        generate(target, output_file)
        generated[target.slug] = Path(output_file).read_text(encoding="utf-8")

    monkeypatch.setattr(match_sync, "generate_ics", capture)
    for slug in ("ceara",) if missing else ("ceara", "fortaleza"):
        sportscore_server.respond("team", slug, {"team": {"slug": slug}, "matches": []})

    if missing:
        with pytest.raises(SystemExit) as exit_info:
            match_sync.main(["sync-all", "--dry-run"])
        assert exit_info.value.code == 1
    else:
        match_sync.main(["sync-all", "--dry-run"])

    assert set(generated) == ({"ceara"} if missing else {"ceara", "fortaleza"})
    assert all(content.startswith("BEGIN:VCALENDAR") for content in generated.values())
    assert f"failed={int(missing)}" in capsys.readouterr().out
    google_access.assert_not_called()
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("configured", [None, "", "custom/google.json"])
def test_credentials_path_is_configurable(monkeypatch, tmp_path, configured):
    monkeypatch.chdir(tmp_path)
    if configured is None:
        monkeypatch.delenv("GOOGLE_CREDENTIALS_FILE", raising=False)
    else:
        monkeypatch.setenv("GOOGLE_CREDENTIALS_FILE", configured)
    expected = configured or "credentials.json"
    path = tmp_path / expected
    loader = Mock()
    monkeypatch.setattr(match_sync.service_account.Credentials, "from_service_account_file", loader)
    monkeypatch.setattr(match_sync, "build", Mock())

    with pytest.raises(FileNotFoundError, match=expected):
        match_sync.get_calendar_service()
    path.parent.mkdir(exist_ok=True)
    path.write_text("{}")
    match_sync.get_calendar_service()

    loader.assert_called_once_with(expected, scopes=match_sync.SCOPES)
