import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.api.v1.admin import validate_score
from app.api.v1.game import _validate_progress_catalog, submit_score, update_progress
from app.api.v1.social import list_achievements
from app.schemas import ProgressUpdate, ScoreSubmission


def sql_result(first=None, rows=None):
    result = MagicMock()
    result.first.return_value = first
    result.mappings.return_value.first.return_value = first
    result.mappings.return_value.all.return_value = rows or []
    return result


class GameProgressIntegrityTests(unittest.TestCase):
    def test_progress_catalog_accepts_known_world_level_and_completed_level(self):
        data = ProgressUpdate(
            current_world_id="world-1", current_level_id="level-1",
            completed_levels=["level-1"], total_play_time_seconds=0, base_version=0,
        )
        connection = MagicMock()
        connection.execute.side_effect = [
            sql_result(first=("world-1",)),
            sql_result(first={"id": "level-1", "world_id": "world-1"}),
            sql_result(rows=[{"id": "level-1"}]),
        ]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with patch("app.api.v1.game.engine", engine):
            _validate_progress_catalog(data)

    def test_progress_catalog_rejects_nonexistent_world_or_level(self):
        data = ProgressUpdate(
            current_world_id="missing", total_play_time_seconds=0, base_version=0,
        )
        connection = MagicMock()
        connection.execute.return_value = sql_result(first=None)
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with patch("app.api.v1.game.engine", engine), self.assertRaises(HTTPException) as error:
            _validate_progress_catalog(data)
        self.assertEqual(error.exception.status_code, 400)

    def test_progress_catalog_rejects_level_from_another_world(self):
        data = ProgressUpdate(
            current_world_id="world-1", current_level_id="level-2",
            total_play_time_seconds=0, base_version=0,
        )
        connection = MagicMock()
        connection.execute.side_effect = [
            sql_result(first=("world-1",)),
            sql_result(first={"id": "level-2", "world_id": "world-2"}),
        ]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with patch("app.api.v1.game.engine", engine), self.assertRaises(HTTPException) as error:
            _validate_progress_catalog(data)
        self.assertEqual(error.exception.status_code, 400)

    def test_progress_catalog_rejects_unknown_completed_levels(self):
        data = ProgressUpdate(
            completed_levels=["missing"], total_play_time_seconds=0, base_version=0,
        )
        connection = MagicMock()
        connection.execute.return_value = sql_result(rows=[])
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with patch("app.api.v1.game.engine", engine), self.assertRaises(HTTPException) as error:
            _validate_progress_catalog(data)
        self.assertEqual(error.exception.status_code, 400)

    def test_progress_write_is_version_conditional_and_preserves_prior_levels(self):
        data = ProgressUpdate(
            current_world_id="world-1", current_level_id="level-1",
            completed_levels=["level-2"], completed_secret_objectives=["cowsmo-hidden-rescue"],
            total_play_time_seconds=20, base_version=3,
        )
        current = {
            "user_id": "user-1", "game_id": "cowsmo_space_rescue", "version": 3,
            "completed_levels": ["level-1"], "completed_secret_objectives": [],
            "total_play_time_seconds": 40,
        }
        progress = MagicMock()
        progress.find_one.return_value = current
        progress.replace_one.return_value = SimpleNamespace(matched_count=1, upserted_id=None)
        database = SimpleNamespace(game_progress=progress)
        connection = MagicMock()
        connection.execute.side_effect = [
            sql_result(first=("world-1",)),
            sql_result(first={"id": "level-1", "world_id": "world-1"}),
            sql_result(rows=[{"id": "level-2"}]),
        ]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with (
            patch("app.api.v1.game.engine", engine),
            patch("app.api.v1.game.db", database),
            patch("app.api.v1.game._record_declared_level_achievements") as record_achievement,
        ):
            result = update_progress(data, user={"_id": "user-1"})

        selector, document = progress.replace_one.call_args.args[:2]
        self.assertEqual(selector["version"], 3)
        self.assertEqual(document["completed_levels"], ["level-1", "level-2"])
        self.assertEqual(document["completed_secret_objectives"], ["cowsmo-hidden-rescue"])
        self.assertEqual(document["total_play_time_seconds"], 40)
        self.assertEqual(document["progress_source"], "client_declared")
        self.assertEqual(result["version"], 4)
        self.assertEqual(document["user_id"], "user-1")
        record_achievement.assert_called_once_with("user-1", ["level-1", "level-2"])

    def test_concurrent_progress_update_returns_conflict_without_overwrite(self):
        data = ProgressUpdate(total_play_time_seconds=10, base_version=3)
        progress = MagicMock()
        progress.find_one.side_effect = [
            {"version": 3},
            {"version": 4},
        ]
        progress.replace_one.return_value = SimpleNamespace(matched_count=0, upserted_id=None)
        database = SimpleNamespace(game_progress=progress)
        with (
            patch("app.api.v1.game.engine"),
            patch("app.api.v1.game.db", database),
            self.assertRaises(HTTPException) as error,
        ):
            update_progress(data, user={"_id": "user-1"})
        self.assertEqual(error.exception.status_code, 409)
        self.assertEqual(error.exception.detail["current_version"], 4)


class GameScoreIntegrityTests(unittest.TestCase):
    def test_new_score_is_stored_as_pending_for_the_authenticated_owner(self):
        scores = MagicMock()
        scores.find_one.return_value = None
        connection = MagicMock()
        connection.execute.side_effect = [
            sql_result(first={"id": "level-1", "world_id": "world-1"}),
            sql_result(first={"id": "season-1"}),
        ]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with (
            patch("app.api.v1.game.db", SimpleNamespace(game_scores=scores)),
            patch("app.api.v1.game.engine", engine),
        ):
            result = submit_score(
                ScoreSubmission(
                    attempt_id="attempt-1", world_id="world-1", level_id="level-1",
                    score=5, duration_seconds=12, platform="unity_windows",
                ),
                user={"_id": "user-1"},
            )
        inserted = scores.insert_one.call_args.args[0]
        self.assertEqual(inserted["user_id"], "user-1")
        self.assertEqual(inserted["validation_status"], "pending")
        self.assertEqual(inserted["submission_source"], "client_declared")
        self.assertEqual(result["status"], "pending")

    def test_score_submission_rejects_wrong_world_for_level(self):
        scores = MagicMock()
        scores.find_one.return_value = None
        connection = MagicMock()
        connection.execute.return_value = sql_result(first={"id": "level-1", "world_id": "world-2"})
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with (
            patch("app.api.v1.game.db", SimpleNamespace(game_scores=scores)),
            patch("app.api.v1.game.engine", engine),
            self.assertRaises(HTTPException) as error,
        ):
            submit_score(
                ScoreSubmission(
                    attempt_id="attempt-1", world_id="world-1", level_id="level-1",
                    score=5, duration_seconds=12, platform="unity_windows",
                ),
                user={"_id": "user-1"},
            )
        self.assertEqual(error.exception.status_code, 400)
        scores.insert_one.assert_not_called()

    def test_replayed_attempt_is_idempotent_for_its_owner(self):
        scores = MagicMock()
        scores.find_one.return_value = {
            "_id": "score-1", "attempt_id": "attempt-1", "user_id": "user-1",
            "validation_status": "pending",
        }
        with patch("app.api.v1.game.db", SimpleNamespace(game_scores=scores)), patch("app.api.v1.game.engine") as engine:
            result = submit_score(
                ScoreSubmission(
                    attempt_id="attempt-1", world_id="world-1", level_id="level-1",
                    score=5, duration_seconds=12, platform="unity_windows",
                ),
                user={"_id": "user-1"},
            )
        self.assertEqual(result["score_id"], "score-1")
        self.assertEqual(result["status"], "pending")
        engine.connect.assert_not_called()
        scores.insert_one.assert_not_called()

    def test_attempt_id_cannot_be_replayed_by_another_user(self):
        scores = MagicMock()
        scores.find_one.return_value = {"_id": "score-1", "user_id": "owner"}
        with patch("app.api.v1.game.db", SimpleNamespace(game_scores=scores)), self.assertRaises(HTTPException) as error:
            submit_score(
                ScoreSubmission(
                    attempt_id="attempt-1", world_id="world-1", level_id="level-1",
                    score=5, duration_seconds=12, platform="unity_windows",
                ),
                user={"_id": "other"},
            )
        self.assertEqual(error.exception.status_code, 409)

    def test_concurrent_duplicate_attempt_returns_the_created_record(self):
        scores = MagicMock()
        scores.find_one.side_effect = [
            None,
            {"_id": "score-1", "user_id": "user-1", "validation_status": "pending"},
        ]
        scores.insert_one.side_effect = DuplicateKeyError("duplicate attempt")
        connection = MagicMock()
        connection.execute.side_effect = [
            sql_result(first={"id": "level-1", "world_id": "world-1"}),
            sql_result(first={"id": "season-1"}),
        ]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        with (
            patch("app.api.v1.game.db", SimpleNamespace(game_scores=scores)),
            patch("app.api.v1.game.engine", engine),
        ):
            result = submit_score(
                ScoreSubmission(
                    attempt_id="attempt-1", world_id="world-1", level_id="level-1",
                    score=5, duration_seconds=12, platform="unity_windows",
                ),
                user={"_id": "user-1"},
            )
        self.assertEqual(result["score_id"], "score-1")

    def test_score_validation_does_not_claim_to_verify_level_completion(self):
        scores = MagicMock()
        scores.find_one.return_value = {
            "user_id": "user-1", "game_id": "cowsmo_space_rescue", "validation_status": "pending",
        }
        scores.update_one.return_value.matched_count = 1
        with patch("app.api.v1.admin.db", SimpleNamespace(game_scores=scores)):
            validate_score("score-1", admin={"_id": "admin-1"})
        self.assertEqual(scores.update_one.call_args.args[1]["$set"]["validation_status"], "validated")
        scores.distinct.assert_not_called()


class AchievementProvenanceTests(unittest.TestCase):
    def test_legacy_achievements_are_returned_as_unverified_without_mutating_storage(self):
        achievements = MagicMock()
        achievements.find.return_value = [{"achievement_id": "old-achievement"}]
        with patch(
            "app.api.v1.social.db",
            SimpleNamespace(user_achievements=achievements),
        ):
            result = list_achievements(user={"_id": "user-1"})
        self.assertEqual(result["items"][0]["award_source"], "legacy_unverified")
        achievements.update_one.assert_not_called()


if __name__ == "__main__":
    unittest.main()
