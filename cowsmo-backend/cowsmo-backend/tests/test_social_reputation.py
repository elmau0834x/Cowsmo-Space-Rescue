import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.core.social_reputation import adjust_reputation


class SocialReputationTests(unittest.TestCase):
    def test_manual_adjustment_at_cap_records_a_zero_effect_without_retry_failure(self):
        profiles = MagicMock()
        profiles.find_one.return_value = {"society_points": 120}
        profiles.update_one.side_effect = [
            SimpleNamespace(matched_count=1, modified_count=0),
            SimpleNamespace(matched_count=1, modified_count=0),
        ]
        reputation_logs = MagicMock()
        reputation_logs.find_one.return_value = None

        with patch(
            "app.core.social_reputation.db",
            SimpleNamespace(profiles=profiles, social_reputation_logs=reputation_logs),
        ):
            points = adjust_reputation(
                "user-1",
                5,
                reason="Ajuste administrativo",
                reference_type="report",
                reference_id="report-1",
                event_key="report:report-1:reported-user",
            )

        self.assertEqual(points, 120)
        self.assertEqual(reputation_logs.update_one.call_args.args[1]["$set"]["change"], 0)
        self.assertEqual(reputation_logs.update_one.call_args.args[1]["$set"]["status"], "applied")


if __name__ == "__main__":
    unittest.main()
