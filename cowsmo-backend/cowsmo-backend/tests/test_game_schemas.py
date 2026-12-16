import unittest

from pydantic import ValidationError

from app.schemas import ProgressUpdate, ScoreSubmission


class GameSchemaValidationTests(unittest.TestCase):
    def test_progress_rejects_negative_or_noninteger_time_and_blank_ids(self):
        for values in (
            {"total_play_time_seconds": -1},
            {"total_play_time_seconds": 1.5},
            {"current_level_id": "  "},
        ):
            with self.subTest(values=values), self.assertRaises(ValidationError):
                ProgressUpdate(**({"total_play_time_seconds": 0, "base_version": 0} | values))

    def test_progress_normalizes_and_deduplicates_level_ids(self):
        progress = ProgressUpdate(
            completed_levels=["level-1", " level-1 "],
            total_play_time_seconds=0,
            base_version=0,
        )
        self.assertEqual(progress.completed_levels, ["level-1"])

    def test_scores_reject_negative_or_noninteger_values_and_blank_ids(self):
        values = {
            "attempt_id": "attempt-1", "world_id": "world-1", "level_id": "level-1",
            "score": 0, "duration_seconds": 1, "platform": "unity_windows",
        }
        for overrides in (
            {"score": -1}, {"score": 1.5}, {"duration_seconds": 0}, {"duration_seconds": -1},
            {"attempt_id": " "}, {"world_id": " "}, {"level_id": " "},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(ValidationError):
                ScoreSubmission(**(values | overrides))


if __name__ == "__main__":
    unittest.main()
