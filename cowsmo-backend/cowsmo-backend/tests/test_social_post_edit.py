import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from app.api.v1.social import update_player_social_post
from app.schemas import SocialPostUpdate


class SocialPostEditTests(unittest.TestCase):
    def test_author_can_update_their_post(self):
        original = {
            "_id": "post-1",
            "author_id": "author-1",
            "zone": "green",
            "country": "México",
            "region": "Yucatán",
            "language": "Español",
            "category": "Original",
            "content": "Texto original",
            "status": "published",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }
        updated = {**original, "content": "Texto actualizado"}
        posts = MagicMock()
        posts.find_one.side_effect = [original, updated]
        posts.update_one.return_value = SimpleNamespace(matched_count=1)

        with (
            patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts)),
            patch("app.api.v1.social.censor_text", side_effect=lambda text: (text, None)),
        ):
            result = update_player_social_post(
                "post-1",
                SocialPostUpdate(content="Texto actualizado"),
                user={"_id": "author-1"},
            )

        self.assertEqual(result["content"], "Texto actualizado")
        self.assertEqual(
            posts.find_one.call_args_list[0].args[0],
            {"_id": "post-1", "author_id": "author-1"},
        )
        self.assertEqual(
            posts.update_one.call_args.args[0],
            {"_id": "post-1", "author_id": "author-1"},
        )

    def test_non_author_cannot_update_the_post(self):
        posts = MagicMock()
        posts.find_one.return_value = None
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts)):
            with self.assertRaises(HTTPException) as error:
                update_player_social_post(
                    "post-1",
                    SocialPostUpdate(content="Intento de edición"),
                    user={"_id": "other-user"},
                )

        self.assertEqual(error.exception.status_code, 404)
        posts.update_one.assert_not_called()

    def test_author_can_change_privacy(self):
        original = {
            "_id": "post-1", "author_id": "author-1", "zone": "green",
            "country": "México", "region": "Yucatán", "language": "Español",
            "category": "Original", "content": "Texto", "status": "published",
            "created_at": datetime.now(timezone.utc), "updated_at": datetime.now(timezone.utc),
        }
        posts = MagicMock()
        posts.find_one.side_effect = [original, {**original, "privacy": "private"}]
        posts.update_one.return_value = SimpleNamespace(matched_count=1)
        with (
            patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts)),
            patch("app.api.v1.social.censor_text", side_effect=lambda text: (text, None)),
            patch("app.api.v1.social.record_user_activity"),
        ):
            result = update_player_social_post("post-1", SocialPostUpdate(privacy="private"), user={"_id": "author-1"})
        self.assertEqual(posts.update_one.call_args.args[1]["$set"]["privacy"], "private")
        self.assertEqual(result["privacy"], "private")


if __name__ == "__main__":
    unittest.main()
