import json
import tempfile
import unittest
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

from nba_oracle.config import DEFAULT_FIXTURE_PATH, ROOT_DIR
from nba_oracle.predictor import evaluate_game
from nba_oracle.replay import run_replay
from nba_oracle.reporting import write_json_report
from nba_oracle.snapshots import SnapshotValidationError, load_game_snapshots, validate_game_snapshot


class OfflineReplayTests(unittest.TestCase):
    def test_saved_decision_matches_generated_report(self):
        example = ROOT_DIR / "docs/examples/dallas-minnesota.json"
        expected = json.loads(example.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            path = write_json_report(run_replay(DEFAULT_FIXTURE_PATH), Path(directory) / "report.json")
            report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([report[key] for key in ("bet_count", "lean_count", "skip_count")], [5, 2, 5])
        row = next(p for p in report["predictions"] if p["game_id"] == expected["game_id"])
        self.assertEqual({key: row[key] for key in expected}, expected)

    def test_market_quote_must_be_available_at_decision_time(self):
        game = load_game_snapshots(DEFAULT_FIXTURE_PATH)[0]
        quote = replace(game.market, market_timestamp=game.decision_time)
        validate_game_snapshot(replace(game, market=quote))
        future = replace(quote, market_timestamp=game.decision_time + timedelta(seconds=1))
        with self.assertRaisesRegex(SnapshotValidationError, "market quote"):
            validate_game_snapshot(replace(game, market=future))

    def test_winner_and_closing_price_cannot_change_pregame_decisions(self):
        for game in load_game_snapshots(DEFAULT_FIXTURE_PATH):
            with self.subTest(game=game.game_id):
                original = evaluate_game(game)
                changed = replace(game, actual_winner=None, market=replace(game.market, close_american=250))
                replay = evaluate_game(changed)
                self.assertEqual(replay.decision, original.decision)
                self.assertEqual(replay.reasons, original.reasons)
                self.assertEqual(replay.model_probability, original.model_probability)
