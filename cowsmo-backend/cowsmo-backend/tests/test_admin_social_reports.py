import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, call, patch

from fastapi import HTTPException

from app.api.v1.admin import resolve_social_report
from app.schemas import SocialReportResolution


class AdminSocialReportTests(unittest.TestCase):
    def test_resolution_adjusts_both_report_parties_and_records_status(self):
        report = {
            "_id": "report-1",
            "reporter_id": "reporter-1",
            "reported_user_id": "reported-1",
            "target_type": "post",
            "target_id": "post-1",
            "post_id": "post-1",
            "status": "pending",
        }
        claimed = {
            **report,
            "status": "reviewing",
            "reviewed_by": "admin-1",
            "resolution": {
                "status": "approved",
                "reported_user_points_change": -8,
                "reporter_points_change": 3,
                "resolution_note": "Reporte confirmado.",
            },
        }
        reports = MagicMock()
        reports.find_one.return_value = report
        reports.find_one_and_update.return_value = claimed
        reports.update_one.return_value = SimpleNamespace(matched_count=1)
        profiles = MagicMock()
        profiles.find_one.return_value = {"_id": "profile"}
        data = SocialReportResolution(
            status="approved",
            reported_user_points_change=-8,
            reporter_points_change=3,
            resolution_note="Reporte confirmado.",
        )

        with (
            patch("app.api.v1.admin.db", SimpleNamespace(social_reports=reports, profiles=profiles)),
            patch("app.api.v1.admin.adjust_reputation") as adjust,
            patch("app.api.v1.admin.create_notification") as notify,
            patch("app.api.v1.admin.record_user_activity") as activity,
        ):
            result = resolve_social_report("report-1", data, admin={"_id": "admin-1"})

        self.assertEqual(result, {"id": "report-1", "status": "approved"})
        self.assertEqual(adjust.call_count, 2)
        self.assertEqual(adjust.call_args_list[0].args[:2], ("reported-1", -8))
        self.assertEqual(adjust.call_args_list[1].args[:2], ("reporter-1", 3))
        self.assertEqual(reports.update_one.call_args.args[0]["status"], "reviewing")
        self.assertEqual(notify.call_count, 2)
        activity.assert_has_calls([
            call("reporter-1", "social_report_resolved", unittest.mock.ANY, unittest.mock.ANY, reference_type="report", reference_id="report-1", metadata={"status": "approved"}),
            call("admin-1", "social_report_resolved", unittest.mock.ANY, unittest.mock.ANY, reference_type="report", reference_id="report-1", metadata={"status": "approved"}),
        ])

    def test_another_admin_cannot_take_over_a_report_under_review(self):
        reports = MagicMock()
        reports.find_one.return_value = {
            "_id": "report-1",
            "reporter_id": "reporter-1",
            "reported_user_id": "reported-1",
            "status": "reviewing",
            "reviewed_by": "admin-2",
        }

        with (
            patch("app.api.v1.admin.db", SimpleNamespace(social_reports=reports)),
            patch("app.api.v1.admin.adjust_reputation") as adjust,
        ):
            with self.assertRaises(HTTPException) as error:
                resolve_social_report(
                    "report-1",
                    SocialReportResolution(status="rejected"),
                    admin={"_id": "admin-1"},
                )

        self.assertEqual(error.exception.status_code, 409)
        adjust.assert_not_called()


if __name__ == "__main__":
    unittest.main()
