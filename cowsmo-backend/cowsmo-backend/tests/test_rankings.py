import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.api.v1.rankings import _calculate


class RankingsTests(unittest.TestCase):
    def test_level_filter_returns_level_position_and_demo_marker(self):
        scores = MagicMock()
        scores.aggregate.return_value = [{
            "_id": "test-player",
            "total_score": 1840,
            "total_time": 212,
            "levels_count": 1,
        }]
        profiles = MagicMock()
        profiles.find_one.return_value = {
            "username": "valeria_rios_demo",
            "display_name": "Valeria Ríos",
            "is_demo": True,
        }
        with patch(
            "app.api.v1.rankings.db",
            SimpleNamespace(game_scores=scores, profiles=profiles),
        ):
            result = _calculate(None, 100, "cowsmo-level-laboratory")

        match = scores.aggregate.call_args.args[0][0]["$match"]
        self.assertEqual(match, {
            "validation_status": "validated",
            "level_id": "cowsmo-level-laboratory",
        })
        pipeline = scores.aggregate.call_args.args[0]
        self.assertEqual(pipeline[1]["$sort"], {"score": -1, "duration_seconds": 1})
        self.assertEqual(
            pipeline[4]["$sort"],
            {"total_score": -1, "total_time": 1, "_id": 1},
        )
        self.assertEqual(result[0]["position"], 1)
        self.assertEqual(result[0]["display_name"], "Valeria Ríos")
        self.assertTrue(result[0]["is_demo"])
        self.assertEqual(result[0]["levels_count"], 1)

    def test_season_and_level_filters_are_applied_together(self):
        scores = MagicMock()
        scores.aggregate.return_value = []
        with patch(
            "app.api.v1.rankings.db",
            SimpleNamespace(game_scores=scores, profiles=MagicMock()),
        ):
            self.assertEqual(
                _calculate("season-1", 25, "cowsmo-level-rescue-nebularis"),
                [],
            )

        match = scores.aggregate.call_args.args[0][0]["$match"]
        self.assertEqual(match, {
            "validation_status": "validated",
            "season_id": "season-1",
            "level_id": "cowsmo-level-rescue-nebularis",
        })


if __name__ == "__main__":
    unittest.main()
