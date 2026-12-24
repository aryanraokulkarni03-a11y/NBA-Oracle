from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from nba_oracle.assembly.live_snapshot_builder import build_live_snapshots
from nba_oracle.config import DEFAULT_LIVE_BUNDLE_PATH
from nba_oracle.http import request_json
from nba_oracle.models import ProviderRecord, ProviderResponse
from nba_oracle.live_reporting import write_live_json_report, write_live_markdown_report
from nba_oracle.providers.injuries import InjuryProvider
from nba_oracle.providers.odds import OddsProvider
from nba_oracle.providers.schedule import ScheduleProvider, _build_odds_fallback_schedule
from nba_oracle.providers.sentiment import SentimentProvider
from nba_oracle.providers.stats import StatsProvider
from nba_oracle.runs.build_live_slate import build_live_slate
from nba_oracle.storage.repository import DualRepository, SupabaseRepository


class Phase2Tests(unittest.TestCase):
    def test_build_live_slate_creates_predictions(self) -> None:
        result = build_live_slate(DEFAULT_LIVE_BUNDLE_PATH)
        self.assertEqual(len(result.snapshots), 3)
        self.assertEqual(len(result.predictions), 3)
        self.assertTrue(any(item.decision == "BET" for item in result.predictions))

    def test_sentiment_can_fail_without_stopping_slate_build(self) -> None:
        payload = json.loads(DEFAULT_LIVE_BUNDLE_PATH.read_text(encoding="utf-8"))
        payload["sentiment"]["success"] = False
        payload["sentiment"]["degraded"] = True
        payload["sentiment"]["error"] = "sentiment_down"
        payload["sentiment"]["records"] = []
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "bundle.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            result = build_live_slate(path)
            self.assertEqual(len(result.snapshots), 3)
            self.assertTrue(any(provider.kind == "sentiment" and provider.degraded for provider in result.providers))

    def test_live_mode_uses_provider_chain(self) -> None:
        decision_time = datetime(2026, 4, 5, 15, 30, tzinfo=timezone.utc)
        schedule = _provider_response(
            "schedule",
            "nba_scoreboard_live",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "away_team": "Boston Celtics",
                    "home_team": "New York Knicks",
                    "tipoff_time": "2026-04-05T17:30:00+00:00",
                },
            ),
        )
        odds = _provider_response(
            "odds",
            "the_odds_api",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "selected_team": "Boston Celtics",
                    "stake_american": -140,
                    "best_american": -135,
                    "close_american": -140,
                    "consensus_probability": 0.59,
                    "signal_delta": 0.0,
                },
            ),
            trust=0.95,
        )
        injuries = _provider_response(
            "injury",
            "espn_injuries",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "signal_delta": 0.015,
                    "summary": "Boston healthier",
                    "confirmation_level": "reported",
                },
            ),
            trust=0.85,
        )
        stats = _provider_response(
            "stats",
            "nba_team_estimated_metrics",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "signal_delta": 0.014,
                    "summary": "Boston net rating edge",
                    "rest_edge": 0,
                },
            ),
            trust=0.91,
        )
        sentiment = _provider_response("sentiment", "reddit_sentiment", decision_time, tuple(), success=False, degraded=True)

        with (
            patch.object(ScheduleProvider, "fetch_live", autospec=True, return_value=schedule) as schedule_fetch,
            patch.object(OddsProvider, "fetch_live", autospec=True, return_value=odds) as odds_fetch,
            patch.object(InjuryProvider, "fetch_live", autospec=True, return_value=injuries) as injury_fetch,
            patch.object(StatsProvider, "fetch_live", autospec=True, return_value=stats) as stats_fetch,
            patch.object(SentimentProvider, "fetch_live", autospec=True, return_value=sentiment) as sentiment_fetch,
        ):
            result = build_live_slate(use_live=True, decision_time=decision_time)

        self.assertEqual(len(result.snapshots), 1)
        self.assertEqual(len(result.predictions), 1)
        self.assertEqual(result.providers[0].kind, "schedule")
        self.assertEqual(schedule_fetch.call_args.args[1], decision_time)
        self.assertEqual(schedule_fetch.call_args.args[2], {})
        self.assertEqual(odds_fetch.call_args.args[2]["schedule"], schedule)
        self.assertEqual(injury_fetch.call_args.args[2]["odds"], odds)
        self.assertEqual(stats_fetch.call_args.args[2]["injury"], injuries)
        self.assertEqual(sentiment_fetch.call_args.args[2]["stats"], stats)

    def test_degraded_injury_provider_uses_placeholder_source(self) -> None:
        decision_time = datetime(2026, 4, 5, 15, 30, tzinfo=timezone.utc)
        schedule = _provider_response(
            "schedule",
            "nba_scoreboard_live",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "away_team": "Boston Celtics",
                    "home_team": "New York Knicks",
                    "tipoff_time": "2026-04-05T17:30:00+00:00",
                },
            ),
        )
        odds = _provider_response(
            "odds",
            "the_odds_api",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "selected_team": "Boston Celtics",
                    "stake_american": -140,
                    "best_american": -135,
                    "close_american": -140,
                    "consensus_probability": 0.59,
                    "signal_delta": 0.0,
                },
            ),
            trust=0.95,
        )
        injuries = _provider_response(
            "injury",
            "espn_injuries",
            decision_time,
            tuple(),
            trust=0.25,
            success=False,
            degraded=True,
            error="injury_source_down",
        )
        stats = _provider_response(
            "stats",
            "nba_team_estimated_metrics",
            decision_time,
            (
                {
                    "game_id": "2026-04-05-bos-nyk",
                    "signal_delta": 0.014,
                    "summary": "Boston net rating edge",
                    "rest_edge": 0,
                },
            ),
            trust=0.91,
        )
        sentiment = _provider_response("sentiment", "reddit_sentiment", decision_time, tuple(), success=False, degraded=True)

        snapshots = build_live_snapshots(decision_time, (schedule, odds, injuries, stats, sentiment))
        self.assertEqual(len(snapshots), 1)
        injury_source = next(source for source in snapshots[0].sources if source.kind == "injury")
        self.assertEqual(injury_source.signal_delta, 0.0)
        self.assertTrue(injury_source.metadata["placeholder"])

    def test_dual_repository_attempts_supabase_and_local(self) -> None:
        decision_time = datetime(2026, 4, 5, 15, 30, tzinfo=timezone.utc)
        result = build_live_slate(DEFAULT_LIVE_BUNDLE_PATH)
        repository = DualRepository(supabase_repository=SupabaseRepository(url="https://example.supabase.co", service_role_key="service-key"))

        with patch("nba_oracle.storage.repository.request_json", return_value=({}, {})) as request_json:
            paths = repository.store_provider_responses(
                "phase2-test-run",
                result.providers,
                decision_time=decision_time,
                snapshot_count=len(result.snapshots),
                prediction_count=len(result.predictions),
            )
            snapshot_path = repository.store_snapshots("phase2-test-run", result.snapshots)
            prediction_path = repository.store_predictions("phase2-test-run", result.predictions)

        self.assertTrue(any(Path(path).is_absolute() and Path(path).is_file() for path in paths), paths)
        self.assertTrue(any(path.startswith("supabase:phase2_provider_runs") for path in paths))
        self.assertIn("supabase:phase2_snapshots", snapshot_path)
        self.assertIn("supabase:phase2_predictions", prediction_path)
        self.assertGreaterEqual(request_json.call_count, 4)

    def test_live_reports_use_reference_labels(self) -> None:
        result = build_live_slate(DEFAULT_LIVE_BUNDLE_PATH)
        with tempfile.TemporaryDirectory() as tmp_dir:
            md_path = Path(tmp_dir) / "report.md"
            json_path = Path(tmp_dir) / "report.json"
            write_live_markdown_report(result, md_path)
            write_live_json_report(result, json_path)
            markdown = md_path.read_text(encoding="utf-8")
            payload = json.loads(json_path.read_text(encoding="utf-8"))

        self.assertIn("Reference book", markdown)
        self.assertIn("Edge vs reference", markdown)
        self.assertIn("reference_bookmaker", payload["predictions"][0])

    def test_request_json_allows_empty_success_body(self) -> None:
        with patch("nba_oracle.http.request_text", return_value=("", {"content-length": "0"})):
            payload, headers = request_json("https://example.com")

        self.assertEqual(payload, {})
        self.assertEqual(headers["content-length"], "0")

    def test_schedule_provider_uses_odds_fallback_for_upcoming_games(self) -> None:
        decision_time = datetime(2026, 4, 3, 10, 58, tzinfo=timezone.utc)
        stale_schedule_payload = {
            "scoreboard": {
                "games": [
                    {
                        "gameTimeUTC": "2026-04-03T02:00:00Z",
                        "gameStatus": 3,
                        "awayTeam": {"teamCity": "Cleveland", "teamName": "Cavaliers", "teamTricode": "CLE"},
                        "homeTeam": {"teamCity": "Golden State", "teamName": "Warriors", "teamTricode": "GSW"},
                    }
                ]
            }
        }
        odds_events = [
            {
                "away_team": "Indiana Pacers",
                "home_team": "Charlotte Hornets",
                "commence_time": "2026-04-03T23:00:00Z",
            }
        ]

        provider = ScheduleProvider()
        with (
            patch("nba_oracle.providers.schedule.nba_scoreboard", None),
            patch("nba_oracle.providers.schedule.ODDS_API_KEY", "test-odds-key"),
            patch(
                "nba_oracle.providers.schedule.request_json",
                side_effect=[(stale_schedule_payload, {}), (odds_events, {})],
            ),
        ):
            response = provider.fetch_live(decision_time, {})

        self.assertTrue(response.success)
        self.assertTrue(response.degraded)
        self.assertEqual(response.name, "nba_schedule_with_odds_fallback")
        self.assertEqual(len(response.records), 1)
        self.assertEqual(response.records[0].data["away_team"], "Indiana Pacers")
        self.assertEqual(response.records[0].data["schedule_origin"], "odds_fallback")

    def test_schedule_odds_fallback_returns_none_without_upcoming_events(self) -> None:
        decision_time = datetime(2026, 4, 3, 10, 58, tzinfo=timezone.utc)
        with (
            patch("nba_oracle.providers.schedule.ODDS_API_KEY", "test-odds-key"),
            patch("nba_oracle.providers.schedule.request_json", return_value=([], {})),
        ):
            response = _build_odds_fallback_schedule(decision_time)

        self.assertIsNone(response)


if __name__ == "__main__":
    unittest.main()


def _provider_response(
    kind: str,
    name: str,
    source_time: datetime,
    rows: tuple[dict[str, object], ...],
    *,
    trust: float = 0.99,
    success: bool = True,
    degraded: bool = False,
    error: str | None = None,
) -> ProviderResponse:
    return ProviderResponse(
        name=name,
        kind=kind,
        source_time=source_time,
        source_version="test-v1",
        trust=trust,
        success=success,
        degraded=degraded,
        records=tuple(
            ProviderRecord(game_id=str(row["game_id"]), data=dict(row))
            for row in rows
        ),
        raw_payload={"rows": list(rows)},
        error=error,
    )
