"""Exercise calendar synchronization through a mocked Google Calendar boundary."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

import match_sync
from sportscore_client import SportScoreMatch

CALENDAR_ID = "calendar@example.invalid"


@pytest.fixture
def now(monkeypatch: pytest.MonkeyPatch) -> datetime:
    fixed = datetime(2030, 1, 15, 12, tzinfo=timezone.utc)

    class FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed.astimezone(tz) if tz is not None else fixed.replace(tzinfo=None)

    monkeypatch.setattr(match_sync, "datetime", FrozenDatetime)
    return fixed


@pytest.fixture
def target() -> match_sync.Target:
    return match_sync.Target("team", "ceara")


@pytest.fixture
def future_match(now: datetime) -> SportScoreMatch:
    return SportScoreMatch(
        slug="ceara-vs-fortaleza",
        path="/football/match/ceara-vs-fortaleza/",
        kickoff=now + timedelta(days=7),
        status="scheduled",
        status_text="Not started",
        competition="Brazilian Serie A",
        round_name="Rodada 19",
        home="Ceará",
        away="Fortaleza",
        location="Castelão",
    )


@pytest.fixture
def calendar_service(monkeypatch: pytest.MonkeyPatch) -> Mock:
    service = Mock(name="calendar_service", spec=["events"])
    events = Mock(name="calendar_events", spec=["list", "insert", "patch", "delete"])
    events.list.return_value.execute.return_value = {"items": []}
    events.insert.return_value.execute.return_value = {"id": "created-event"}
    service.events.return_value = events
    monkeypatch.setattr(match_sync, "get_calendar_service", Mock(return_value=service))
    return service


@pytest.fixture
def loaded_matches(monkeypatch: pytest.MonkeyPatch, future_match: SportScoreMatch) -> Mock:
    loader = Mock(return_value=[future_match])
    monkeypatch.setattr(match_sync, "load_matches", loader)
    return loader


def test_list_calendar_events_follows_tokens_even_when_an_intermediate_page_is_empty(
    calendar_service: Mock, now: datetime
) -> None:
    first = {"id": "first"}
    last = {"id": "last"}
    events = calendar_service.events.return_value
    events.list.return_value.execute.side_effect = [
        {"items": [first], "nextPageToken": "second-page"},
        {"nextPageToken": "third-page"},
        {"items": [last]},
    ]

    result = match_sync.list_calendar_events(calendar_service, CALENDAR_ID)

    assert result == [first, last]
    assert [call.kwargs["pageToken"] for call in events.list.call_args_list] == [
        None,
        "second-page",
        "third-page",
    ]
    for call in events.list.call_args_list:
        assert call.kwargs["calendarId"] == CALENDAR_ID
        assert call.kwargs["singleEvents"] is True
        assert call.kwargs["showDeleted"] is False
        assert datetime.fromisoformat(call.kwargs["timeMin"]) < now
        assert datetime.fromisoformat(call.kwargs["timeMax"]) > now


@pytest.mark.parametrize("response", [{}, {"items": []}])
def test_list_calendar_events_accepts_an_empty_calendar(
    calendar_service: Mock, now: datetime, response: dict
) -> None:
    events = calendar_service.events.return_value
    events.list.return_value.execute.return_value = response

    assert match_sync.list_calendar_events(calendar_service, CALENDAR_ID) == []

    events.list.assert_called_once()


def test_sync_creates_a_future_match_with_calendar_metadata(
    calendar_service: Mock,
    loaded_matches: Mock,
    future_match: SportScoreMatch,
    target: match_sync.Target,
    capsys: pytest.CaptureFixture[str],
) -> None:
    match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    loaded_matches.assert_called_once_with(target)
    events = calendar_service.events.return_value
    events.insert.assert_called_once()
    events.insert.return_value.execute.assert_called_once_with()
    assert events.insert.call_args.kwargs["calendarId"] == CALENDAR_ID
    body = events.insert.call_args.kwargs["body"]
    assert body["summary"] == "Ceará x Fortaleza"
    assert body["location"] == "Castelão"
    assert body["start"] == {
        "dateTime": future_match.kickoff.isoformat(),
        "timeZone": "America/Fortaleza",
    }
    assert datetime.fromisoformat(body["end"]["dateTime"]) - future_match.kickoff == timedelta(
        hours=2
    )
    assert body["iCalUID"].endswith("@match-calendar-sync")
    private = body["extendedProperties"]["private"]
    assert private["provider"] == "sportscore"
    assert private["target"] == "team:ceara"
    assert private["providerStatus"] == "scheduled"
    assert private["occurrence"] == future_match.occurrence_key
    events.patch.assert_not_called()
    events.delete.assert_not_called()
    assert "matches=1 created=1 updated=0" in capsys.readouterr().out


def test_sync_updates_an_existing_occurrence_without_creating_a_duplicate(
    calendar_service: Mock,
    loaded_matches: Mock,
    future_match: SportScoreMatch,
    target: match_sync.Target,
    capsys: pytest.CaptureFixture[str],
) -> None:
    events = calendar_service.events.return_value
    events.list.return_value.execute.return_value = {
        "items": [
            {
                "id": "existing-event",
                "summary": "Outdated summary",
                "extendedProperties": {
                    "private": {
                        "provider": "sportscore",
                        "target": target.key,
                        "occurrence": future_match.occurrence_key,
                    }
                },
            }
        ]
    }

    match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    events.patch.assert_called_once()
    events.patch.return_value.execute.assert_called_once_with()
    arguments = events.patch.call_args.kwargs
    assert arguments["calendarId"] == CALENDAR_ID
    assert arguments["eventId"] == "existing-event"
    assert arguments["body"]["summary"] == "Ceará x Fortaleza"
    assert "iCalUID" not in arguments["body"]
    events.insert.assert_not_called()
    events.delete.assert_not_called()
    assert "matches=1 created=0 updated=1" in capsys.readouterr().out


def test_sync_moves_a_postponed_event_instead_of_creating_another(
    calendar_service: Mock,
    loaded_matches: Mock,
    future_match: SportScoreMatch,
    target: match_sync.Target,
) -> None:
    previous = replace(
        future_match, kickoff=future_match.kickoff - timedelta(days=40), status="postponed"
    )
    events = calendar_service.events.return_value
    events.list.return_value.execute.return_value = {
        "items": [
            {
                "id": "postponed-event",
                "start": {"dateTime": previous.kickoff.isoformat()},
                "extendedProperties": {
                    "private": {
                        "provider": "sportscore",
                        "target": target.key,
                        "occurrence": previous.occurrence_key,
                        "matchSlug": previous.slug,
                        "home": "ceara",
                        "away": "fortaleza",
                        "providerStatus": "postponed",
                    }
                },
            }
        ]
    }

    match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    events.patch.assert_called_once()
    arguments = events.patch.call_args.kwargs
    assert arguments["eventId"] == "postponed-event"
    assert arguments["body"]["start"]["dateTime"] == future_match.kickoff.isoformat()
    assert arguments["body"]["extendedProperties"]["private"]["providerStatus"] == "scheduled"
    events.insert.assert_not_called()
    events.delete.assert_not_called()


@pytest.mark.parametrize("status", ["scheduled", "final"])
def test_sync_skips_past_matches_that_do_not_need_an_event(
    calendar_service: Mock,
    loaded_matches: Mock,
    future_match: SportScoreMatch,
    target: match_sync.Target,
    now: datetime,
    status: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    loaded_matches.return_value = [
        replace(future_match, kickoff=now - timedelta(days=1), status=status)
    ]

    match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    events = calendar_service.events.return_value
    events.insert.assert_not_called()
    events.patch.assert_not_called()
    events.delete.assert_not_called()
    output = capsys.readouterr().out
    assert "[GCAL][skipped-past]" in output
    assert "matches=1 created=0 updated=0" in output


@pytest.mark.parametrize("status", ["live", "postponed", "canceled"])
def test_sync_keeps_actionable_past_matches_visible(
    calendar_service: Mock,
    loaded_matches: Mock,
    future_match: SportScoreMatch,
    target: match_sync.Target,
    now: datetime,
    status: str,
) -> None:
    loaded_matches.return_value = [
        replace(future_match, kickoff=now - timedelta(days=1), status=status)
    ]

    match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    events = calendar_service.events.return_value
    events.insert.assert_called_once()
    private = events.insert.call_args.kwargs["body"]["extendedProperties"]["private"]
    assert private["providerStatus"] == status


def test_sync_propagates_provider_failure_before_accessing_calendar_events(
    calendar_service: Mock, loaded_matches: Mock, target: match_sync.Target
) -> None:
    loaded_matches.side_effect = RuntimeError("Provider unavailable")

    with pytest.raises(RuntimeError, match="Provider unavailable"):
        match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    calendar_service.events.assert_not_called()


def test_sync_refuses_to_modify_an_ambiguous_calendar_occurrence(
    calendar_service: Mock,
    loaded_matches: Mock,
    future_match: SportScoreMatch,
    target: match_sync.Target,
) -> None:
    events = calendar_service.events.return_value
    events.list.return_value.execute.return_value = {
        "items": [
            {
                "id": event_id,
                "extendedProperties": {
                    "private": {
                        "provider": "sportscore",
                        "target": target.key,
                        "occurrence": future_match.occurrence_key,
                    }
                },
            }
            for event_id in ("duplicate-one", "duplicate-two")
        ]
    }

    with pytest.raises(RuntimeError, match="Ambiguous calendar occurrence"):
        match_sync.sync_to_google_calendar(target, CALENDAR_ID)

    events.insert.assert_not_called()
    events.patch.assert_not_called()
    events.delete.assert_not_called()
