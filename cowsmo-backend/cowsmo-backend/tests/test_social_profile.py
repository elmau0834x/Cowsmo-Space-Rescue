import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from pydantic import ValidationError
from pymongo.errors import DuplicateKeyError

from app.api.v1.profiles import get_profile, update_profile
from app.api.v1.admin import list_social_conduct_log
from app.api.v1.social import (
    create_social_comment,
    hide_social_content,
    like_social_post,
    report_social_content,
)
from app.core.social_reputation import (
    ensure_reputation_initialized,
    penalize_reputation,
    reward_reputation_point,
)
from app.schemas import ProfileUpdate, SocialCommentCreate, SocialHideCreate, SocialReportCreate


class SocialProfileTests(unittest.TestCase):
    def test_profile_customization_only_accepts_catalog_frames_and_badges(self):
        self.assertEqual(
            ProfileUpdate(equipped_frame="winter", featured_badges=["first_steps"]).equipped_frame,
            "winter",
        )
        for values in (
            {"equipped_frame": "custom"},
            {"featured_badges": ["unknown"]},
            {"featured_badges": ["first_steps"] * 4},
            {"avatar_url": "data:text/html;base64,Zm9v"},
        ):
            with self.subTest(values=values), self.assertRaises(ValidationError):
                ProfileUpdate(**values)

    def test_profile_cannot_feature_a_locked_badge(self):
        collection = MagicMock()
        collection.find.return_value = []
        with patch("app.api.v1.profiles.db", SimpleNamespace(user_achievements=collection)):
            with self.assertRaises(HTTPException) as error:
                update_profile(ProfileUpdate(featured_badges=["first_steps"]), user={"_id": "user-1"})
        self.assertEqual(error.exception.status_code, 403)

    def test_profile_cannot_feature_a_legacy_badge_without_review_source(self):
        collection = MagicMock()
        collection.find.return_value = [{"badge_id": "first_steps"}]
        with patch("app.api.v1.profiles.db", SimpleNamespace(user_achievements=collection)):
            with self.assertRaises(HTTPException) as error:
                update_profile(ProfileUpdate(featured_badges=["first_steps"]), user={"_id": "user-1"})
        self.assertEqual(error.exception.status_code, 403)

    def test_profile_does_not_present_legacy_badge_as_admin_approved(self):
        profiles = MagicMock()
        profiles.find_one.return_value = {"user_id": "user-1"}
        achievements = MagicMock()
        achievements.find.return_value = [
            {"badge_id": "first_steps", "unlocked_at": "legacy"},
            {"badge_id": "hidden_champion", "award_source": "server_verified", "unlocked_at": "reviewed"},
        ]
        with (
            patch("app.api.v1.profiles.db", SimpleNamespace(profiles=profiles, user_achievements=achievements)),
            patch("app.api.v1.profiles.ensure_reputation_initialized"),
        ):
            profile = get_profile(user={"_id": "user-1"})
        self.assertEqual([badge["unlocked_at"] for badge in profile["unlocked_badges"]], ["reviewed"])

    def test_like_is_idempotent_when_already_liked(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "status": "published", "likes_count": 4}
        likes = MagicMock()
        likes.insert_one.side_effect = DuplicateKeyError("already liked")
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_likes=likes)):
            result = like_social_post("post-1", user={"_id": "user-1"})
        self.assertEqual(result, {"liked": True, "likes_count": 4})
        posts.update_one.assert_not_called()

    def test_like_persists_and_increments_the_post_counter(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "status": "published", "likes_count": 4}
        posts.find_one_and_update.return_value = {"_id": "post-1", "status": "published", "likes_count": 5}
        likes = MagicMock()
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_likes=likes)):
            result = like_social_post("post-1", user={"_id": "user-1"})
        self.assertEqual(result, {"liked": True, "likes_count": 5})
        likes.insert_one.assert_called_once()
        posts.find_one_and_update.assert_called_once()

    def test_like_awards_a_single_point_once_when_the_post_reaches_500_likes(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "status": "published", "likes_count": 499}
        posts.find_one_and_update.return_value = {
            "_id": "post-1", "status": "published", "likes_count": 500, "author_id": "author-1",
        }
        posts.update_one.return_value = SimpleNamespace(modified_count=1)
        likes = MagicMock()
        users = MagicMock()
        users.find_one.return_value = {"_id": "author-1", "role": "user"}
        profiles = MagicMock()
        profiles.find_one.return_value = {"display_name": "Lector"}
        with (
            patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_likes=likes, users=users, profiles=profiles)),
            patch("app.api.v1.social.reward_reputation_point") as reward,
            patch("app.api.v1.social.create_notification") as notify,
        ):
            result = like_social_post("post-1", user={"_id": "reader-1"})
        self.assertEqual(result["likes_count"], 500)
        self.assertEqual(reward.call_args.args[0], "author-1")
        self.assertEqual(reward.call_args.kwargs["event_key"], "reward:post:post-1:500-likes")
        notify.assert_called_once()

    def test_censored_comment_is_published_and_penalizes_the_author(self):
        post_collection = MagicMock()
        post_collection.find_one.return_value = {"_id": "post-1", "status": "published"}
        profile_collection = MagicMock()
        profile_collection.find_one.return_value = {"display_name": "Explorador", "avatar_url": None}
        comments_collection = MagicMock()
        database = SimpleNamespace(
            social_posts=post_collection,
            social_comments=comments_collection,
            profiles=profile_collection,
        )
        with (
            patch("app.api.v1.social.db", database),
            patch("app.api.v1.social.ensure_reputation_initialized", return_value=100),
            patch("app.api.v1.social.penalize_reputation", return_value=95) as penalize,
        ):
            result = create_social_comment(
                "post-1",
                SocialCommentCreate(text="Esto es una mierda"),
                user={"_id": "commenter-1"},
            )
        saved = comments_collection.insert_one.call_args.args[0]
        self.assertTrue(saved["moderation_censored"])
        self.assertEqual(saved["status"], "published")
        self.assertEqual(result["society_points"], 95)
        self.assertEqual(penalize.call_args.args[0], "commenter-1")
        self.assertEqual(penalize.call_args.kwargs["reference_type"], "comment")
        post_collection.update_one.assert_called_once()

    def test_reply_must_belong_to_the_same_post(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "status": "published"}
        comments = MagicMock()
        comments.find_one.return_value = None
        database = SimpleNamespace(social_posts=posts, social_comments=comments)
        with patch("app.api.v1.social.db", database):
            with self.assertRaises(HTTPException) as error:
                create_social_comment(
                    "post-1",
                    SocialCommentCreate(text="Respuesta", parent_comment_id="comment-from-another-post"),
                    user={"_id": "commenter-1"},
                )
        self.assertEqual(error.exception.status_code, 404)

    def test_reputation_initialization_migrates_existing_negative_scores_to_100(self):
        profiles = MagicMock()
        profiles.find_one.return_value = {"society_points": 100}
        with patch("app.core.social_reputation.db", SimpleNamespace(profiles=profiles)):
            self.assertEqual(ensure_reputation_initialized("user-1"), 100)
        profiles.update_one.assert_called_once()

    def test_reputation_penalty_records_the_actual_point_change(self):
        profiles = MagicMock()
        profiles.find_one.side_effect = [{"society_points": 95}, {"society_points": 95}]
        logs = MagicMock()
        with patch("app.core.social_reputation.db", SimpleNamespace(profiles=profiles, social_reputation_logs=logs)):
            self.assertEqual(penalize_reputation("user-1"), 90)
        self.assertEqual(profiles.update_one.call_args.args[0], {"user_id": "user-1", "society_points": 95})
        log_entry = logs.insert_one.call_args.args[0]
        self.assertEqual(log_entry["change"], -5)
        self.assertEqual(log_entry["points_before"], 95)
        self.assertEqual(log_entry["points_after"], 90)

    def test_reputation_penalty_at_zero_is_recorded_without_underflow(self):
        profiles = MagicMock()
        profiles.find_one.side_effect = [{"society_points": 0}, {"society_points": 0}]
        logs = MagicMock()
        with patch("app.core.social_reputation.db", SimpleNamespace(profiles=profiles, social_reputation_logs=logs)):
            self.assertEqual(penalize_reputation("user-1"), 0)
        log_entry = logs.insert_one.call_args.args[0]
        self.assertEqual(log_entry["change"], 0)
        self.assertEqual(log_entry["requested_change"], -5)
        self.assertEqual(log_entry["points_after"], 0)

    def test_reputation_reward_cannot_exceed_120(self):
        profiles = MagicMock()
        profiles.find_one.return_value = {"society_points": 120}
        logs = MagicMock()
        with patch("app.core.social_reputation.db", SimpleNamespace(profiles=profiles, social_reputation_logs=logs)):
            self.assertFalse(reward_reputation_point("user-1"))
        logs.insert_one.assert_not_called()

    def test_reputation_event_key_prevents_duplicate_changes(self):
        profiles = MagicMock()
        profiles.find_one.side_effect = [{"society_points": 100}, {"society_points": 100}, {"society_points": 95}]
        logs = MagicMock()
        logs.find_one.side_effect = [
            None,
            {"points_after": 95, "change": -5, "status": "applied"},
        ]
        with patch("app.core.social_reputation.db", SimpleNamespace(profiles=profiles, social_reputation_logs=logs)):
            first = penalize_reputation("user-1", event_key="moderation:post:post-1")
            second = penalize_reputation("user-1", event_key="moderation:post:post-1")
        self.assertEqual(first, 95)
        self.assertEqual(second, 95)
        logs.insert_one.assert_called_once()

    def test_admin_conduct_log_filters_and_includes_account_names(self):
        entry = {
            "_id": "entry-1",
            "user_id": "user-1",
            "change": -5,
            "points_before": 100,
            "points_after": 95,
            "event_type": "decrease",
            "reason": "Comentario censurado",
            "created_at": "2026-11-21T00:00:00Z",
        }
        log_cursor = MagicMock()
        log_cursor.sort.return_value = log_cursor
        log_cursor.skip.return_value = log_cursor
        log_cursor.limit.return_value = log_cursor
        log_cursor.__iter__.return_value = iter([entry])
        profiles = MagicMock()
        profiles.find.return_value = [{"user_id": "user-1", "username": "explorador", "display_name": "Explorador"}]
        logs = MagicMock()
        logs.count_documents.return_value = 1
        logs.find.return_value = log_cursor
        with patch("app.api.v1.admin.db", SimpleNamespace(social_reputation_logs=logs, profiles=profiles)):
            result = list_social_conduct_log(direction="decrease", admin={"_id": "admin-1"})
        self.assertEqual(logs.count_documents.call_args.args[0]["change"], {"$lt": 0})
        self.assertEqual(result["items"][0]["id"], "entry-1")
        self.assertEqual(result["items"][0]["username"], "explorador")

    def test_hiding_a_profile_stores_a_private_author_preference(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "status": "published", "author_id": "author-1"}
        hidden = MagicMock()
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, hidden_social_items=hidden)):
            hide_social_content("post-1", SocialHideCreate(scope="author"), user={"_id": "reader-1"})
        saved = hidden.insert_one.call_args.args[0]
        self.assertEqual(saved["user_id"], "reader-1")
        self.assertEqual(saved["target_type"], "author")
        self.assertEqual(saved["target_id"], "author-1")

    def test_profile_report_targets_the_post_author(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "status": "published", "author_id": "author-1"}
        reports = MagicMock()
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_reports=reports)):
            result = report_social_content(
                "post-1",
                SocialReportCreate(target="profile", reason="Contenido inapropiado"),
                user={"_id": "reporter-1"},
            )
        self.assertTrue(result["message"].startswith("Reporte enviado"))
        saved = reports.insert_one.call_args.args[0]
        self.assertEqual(saved["target_type"], "profile")
        self.assertEqual(saved["target_id"], "author-1")


if __name__ == "__main__":
    unittest.main()
