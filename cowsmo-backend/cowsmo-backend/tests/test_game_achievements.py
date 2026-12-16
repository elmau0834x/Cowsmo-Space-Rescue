import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.api.v1.game import _record_declared_level_achievements


class GameAchievementTests(unittest.TestCase):
    def test_new_first_step_record_is_client_declared_and_does_not_issue_badge(self):
        achievement = {
            "id": "cowsmo-ach-first-step",
            "name": "Primeros pasos",
            "description": "Completa tu primer nivel.",
            "condition_type": "levels_completed",
            "condition_value": 1,
        }
        mysql_connection = MagicMock()
        mysql_connection.execute.return_value.mappings.return_value.all.return_value = [achievement]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = mysql_connection
        user_achievements = MagicMock()
        user_achievements.update_one.return_value = SimpleNamespace(upserted_id="achievement-1", modified_count=0)

        with (
            patch("app.api.v1.game.engine", engine),
            patch("app.api.v1.game.db", SimpleNamespace(user_achievements=user_achievements)),
            patch("app.api.v1.game.create_notification") as notify,
        ):
            _record_declared_level_achievements("user-1", ["level-1"])

        update = user_achievements.update_one.call_args.args[1]
        self.assertEqual(update["$setOnInsert"]["award_source"], "client_declared")
        self.assertNotIn("badge_id", update["$setOnInsert"])
        self.assertEqual(notify.call_count, 1)
        self.assertEqual(notify.call_args_list[0].kwargs["metadata"]["award_source"], "client_declared")

    def test_existing_first_step_record_is_not_reclassified_from_client_progress(self):
        achievement = {
            "id": "cowsmo-ach-first-step",
            "name": "Primeros pasos",
            "description": "Completa tu primer nivel.",
            "condition_type": "levels_completed",
            "condition_value": 1,
        }
        mysql_connection = MagicMock()
        mysql_connection.execute.return_value.mappings.return_value.all.return_value = [achievement]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = mysql_connection
        user_achievements = MagicMock()
        user_achievements.update_one.return_value = SimpleNamespace(upserted_id=None, modified_count=1)

        with (
            patch("app.api.v1.game.engine", engine),
            patch("app.api.v1.game.db", SimpleNamespace(user_achievements=user_achievements)),
            patch("app.api.v1.game.create_notification") as notify,
        ):
            _record_declared_level_achievements("user-1", ["level-1"])

        self.assertEqual(notify.call_count, 0)
        update = user_achievements.update_one.call_args.args[1]
        self.assertIn("$setOnInsert", update)
        self.assertNotIn("$set", update)

    def test_secret_objective_is_not_unlocked_from_level_validation(self):
        achievement = {
            "id": "cowsmo-ach-hidden-champion",
            "name": "Logro oculto",
            "description": "Descubre el objetivo secreto.",
            "condition_type": "secret_objective",
            "condition_value": 1,
        }
        mysql_connection = MagicMock()
        mysql_connection.execute.return_value.mappings.return_value.all.return_value = [achievement]
        engine = MagicMock()
        engine.connect.return_value.__enter__.return_value = mysql_connection
        user_achievements = MagicMock()
        user_achievements.update_one.return_value = SimpleNamespace(upserted_id="achievement-hidden", modified_count=0)

        with (
            patch("app.api.v1.game.engine", engine),
            patch("app.api.v1.game.db", SimpleNamespace(user_achievements=user_achievements)),
            patch("app.api.v1.game.create_notification") as notify,
        ):
            _record_declared_level_achievements("user-1", [])

        user_achievements.update_one.assert_not_called()
        notify.assert_not_called()
        statement = mysql_connection.execute.call_args.args[0].text
        self.assertIn("condition_type='levels_completed'", statement)

    def test_fixed_secret_objective_id_is_required(self):
        from pydantic import ValidationError
        from app.schemas import ProgressUpdate

        with self.assertRaises(ValidationError):
            ProgressUpdate(
                completed_secret_objectives=["made-up-objective"],
                total_play_time_seconds=0,
                base_version=0,
            )


if __name__ == "__main__":
    unittest.main()
