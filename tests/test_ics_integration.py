from datetime import datetime, timezone

import pytest
from curl_cffi.requests.exceptions import HTTPError

import match_sync
from sportscore_client import SportScoreProvider


@pytest.fixture
def local_app(monkeypatch, sportscore_server):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            instant = datetime(2030, 1, 1, tzinfo=timezone.utc)
            return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)

    providers = []

    def provider():
        client = SportScoreProvider(base_url=sportscore_server.url, retries=0, timeout=2)
        providers.append(client)
        return client

    monkeypatch.setattr(match_sync, "datetime", Clock)
    monkeypatch.setattr(match_sync, "SportScoreProvider", provider)
    try:
        yield sportscore_server
    finally:
        for client in providers:
            client.session.close()


def fixture_match(**overrides):
    payload = {
        "home": "Ceará",
        "away": "Fortaleza",
        "time": "2030-01-12T20:30:00-03:00",
        "status": "upcoming",
        "competition": "Brazilian Serie A",
        "url": "/football/match/ceara-vs-fortaleza/",
        "venue": "Arena; Setor A, CE\nPortão \\2",
    }
    return {**payload, **overrides}


@pytest.mark.parametrize("target_type", ["team", "competition"])
def test_cli_generates_ics_from_local_provider(local_app, tmp_path, target_type):
    payload = fixture_match()
    for slug in ("ceara", "fortaleza"):
        local_app.respond("team", slug, {"team": {"slug": slug}, "matches": [payload]})
    local_app.respond(
        "standings",
        "brazilian-serie-a",
        {
            "competition": "Brazilian Serie A",
            "competition_slug": "brazilian-serie-a",
            "tables": [{"rows": [{"team_slug": "ceara"}, {"team_slug": "fortaleza"}]}],
        },
    )
    local_app.respond("bracket", "brazilian-serie-a", {"rounds": []})
    slug = "ceara" if target_type == "team" else "brazilian-serie-a"
    output = tmp_path / "fixtures.ics"

    match_sync.main(["ics", "--target-type", target_type, "--slug", slug, "--output", str(output)])

    content = output.read_bytes()
    assert content.startswith(b"BEGIN:VCALENDAR\r\n")
    assert content.endswith(b"END:VCALENDAR\r\n")
    assert b"\n" not in content.replace(b"\r\n", b"")
    text = content.decode()
    assert text.count("BEGIN:VEVENT") == 1
    assert "DTSTART:20300112T233000Z\r\n" in text
    assert "DTEND:20300113T013000Z\r\n" in text
    assert "SUMMARY:Ceará x Fortaleza\r\n" in text
    assert r"LOCATION:Arena\; Setor A\, CE\nPortão \\2" in text
    assert "Dados por SportScore: https://sportscore.com/" in text
    assert all(query["sport"] == ["football"] for _, query in local_app.requests)

    previous_uid = next(line for line in text.splitlines() if line.startswith("UID:"))
    match_sync.main(["ics", "--target-type", target_type, "--slug", slug, "--output", str(output)])
    assert previous_uid in output.read_text()


def test_ics_excludes_past_games_but_preserves_canceled_games(local_app, tmp_path):
    local_app.respond(
        "team",
        "ceara",
        {
            "team": {"slug": "ceara"},
            "matches": [
                fixture_match(time="2029-12-30T20:30:00-03:00", status="finished"),
                fixture_match(time="2029-12-31T20:30:00-03:00", status="upcoming"),
                fixture_match(time="2029-12-29T20:30:00-03:00", status="canceled"),
                fixture_match(),
            ],
        },
    )
    output = tmp_path / "fixtures.ics"

    match_sync.main(["ics", "--target-type", "team", "--slug", "ceara", "-o", str(output)])

    content = output.read_text()
    assert content.count("BEGIN:VEVENT") == 2
    assert "SUMMARY:CANCELADO — Ceará x Fortaleza" in content
    assert "DTSTART:20291230" not in content
    assert "DTSTART:20291231" not in content


def test_provider_challenge_fails_without_creating_an_empty_calendar(local_app, tmp_path):
    local_app.respond(
        "team",
        "ceara",
        {},
        status=403,
        headers={"CF-Mitigated": "challenge", "CF-Ray": "fixture-ray"},
    )
    output = tmp_path / "fixtures.ics"

    with pytest.raises(HTTPError, match="Cloudflare.*fixture-ray"):
        match_sync.main(["ics", "--target-type", "team", "--slug", "ceara", "-o", str(output)])

    assert not output.exists()
