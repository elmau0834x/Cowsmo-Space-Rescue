import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from pydantic import ValidationError

from app.api.v1.admin import update_social_post
from app.core.content_moderation import moderation_violation, censor_text
from app.schemas import SocialPostCreate, SocialPostUpdate


class ContentModerationTests(unittest.TestCase):
    def test_allows_normal_community_content(self):
        self.assertIsNone(moderation_violation("Cuidemos el agua y compartamos ideas para reutilizar materiales."))

    def test_blocks_accents_case_and_punctuation_variants(self):
        self.assertEqual(moderation_violation("¡MÍ.E.R.D.A!"), "lenguaje ofensivo")

    def test_blocks_direct_threats(self):
        self.assertEqual(moderation_violation("Te voy a matar"), "amenazas o incitación a la violencia")

    def test_does_not_match_a_blocked_word_inside_another_word(self):
        self.assertIsNone(moderation_violation("Me gustan los hongos shiitake."))

    def test_censors_offensive_content_in_create_and_update_schemas(self):
        post = SocialPostCreate(
            zone="green",
            country="México",
            region="Yucatán",
            language="Español",
            category="Reciclaje",
            content="Esta palabra es una mierda",
        )
        censored, reason = censor_text(post.content)
        self.assertIn("censurado", censored)
        self.assertEqual(reason, "lenguaje ofensivo")
        self.assertIsInstance(SocialPostUpdate(content="Esta palabra es una mierda"), SocialPostUpdate)

    def test_censors_a_stored_post_instead_of_refusing_publication(self):
        collection = MagicMock()
        original = {
            "_id": "post-1",
            "status": "draft",
            "category": "Reciclaje",
            "content": "Esta palabra es una mierda",
            "zone": "green",
            "country": "México",
            "region": "Yucatán",
            "language": "Español",
            "created_at": "2026-11-20T00:00:00Z",
            "updated_at": "2026-11-20T00:00:00Z",
        }
        censored = {
            **original,
            "status": "published",
            "content": "[Contenido censurado por el filtro de convivencia]",
            "moderation_censored": True,
        }
        collection.find_one.side_effect = [original, censored]
        collection.update_one.return_value = SimpleNamespace(matched_count=1)
        with patch("app.api.v1.admin.db", SimpleNamespace(social_posts=collection)):
            result = update_social_post(
                "post-1",
                SocialPostUpdate(status="published"),
                admin={"_id": "admin-1"},
            )
        self.assertTrue(result["moderation_censored"])
        self.assertIn("censurado", result["content"])


if __name__ == "__main__":
    unittest.main()
