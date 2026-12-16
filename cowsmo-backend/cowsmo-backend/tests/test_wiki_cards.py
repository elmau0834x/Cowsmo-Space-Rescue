import unittest
from collections import Counter
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.api.v1.admin import create_article
from app.api.v1.public import list_public_articles
from app.schemas import WikiCreate
from scripts.seed_wiki import (
    LEGACY_DUPLICATE_ARTICLE_IDS,
    load_articles,
    seed_wiki,
    unpublish_legacy_duplicate_articles,
)


class WikiCardTests(unittest.TestCase):
    def test_editorial_content_has_all_categories_and_valid_details(self):
        articles = load_articles()
        self.assertEqual(Counter(item["category"] for item in articles), {
            "Mundos": 2, "Personajes": 11, "Insignias": 9,
            "Niveles": 7, "Mapas": 9, "Historia": 14,
        })
        self.assertEqual(len({item["slug"] for item in articles}), 52)
        self.assertEqual(len({item["details"]["record_code"] for item in articles}), 52)
        for item in articles:
            WikiCreate.model_validate(item)
            self.assertTrue(item["content"])
            self.assertTrue(item["details"]["description"])
            if item["category"] in {"Insignias", "Mapas"}:
                self.assertIn("validación", item["details"]["editorial_note"])
        last_act = next(item for item in articles if item["details"]["record_code"] == "WC-052")
        self.assertIn("Poco a poco", last_act["details"]["full_story"])

    def test_wiki_seed_is_idempotent_and_preserves_existing_content(self):
        class Collection:
            def __init__(self):
                self.documents = {"cowsmo-wiki-wc-001": {"title": "Contenido editado"}}

            def update_one(self, query, update, upsert):
                self.assert_upsert = upsert
                article_id = query["_id"]
                if article_id in self.documents:
                    return SimpleNamespace(upserted_id=None)
                self.documents[article_id] = update["$setOnInsert"]
                return SimpleNamespace(upserted_id=article_id)

            def update_many(self, query, update):
                self.cleanup_query = query
                self.cleanup_update = update
                return SimpleNamespace(modified_count=0)

        collection = Collection()
        self.assertEqual(seed_wiki(collection), 51)
        self.assertEqual(seed_wiki(collection), 0)
        self.assertEqual(collection.documents["cowsmo-wiki-wc-001"]["title"], "Contenido editado")
        self.assertEqual(len(collection.documents), 52)
        self.assertEqual(collection.cleanup_query["_id"]["$in"], LEGACY_DUPLICATE_ARTICLE_IDS)
        self.assertEqual(collection.cleanup_update["$set"]["status"], "draft")

    def test_legacy_duplicate_articles_are_unpublished_only_for_demo_author(self):
        collection = MagicMock()
        collection.update_many.return_value.modified_count = 4

        updated = unpublish_legacy_duplicate_articles(collection, "timestamp")

        self.assertEqual(updated, 4)
        query, update = collection.update_many.call_args.args
        self.assertEqual(query["_id"]["$in"], LEGACY_DUPLICATE_ARTICLE_IDS)
        self.assertEqual(query["author_id"], "cowsmo-demo-admin")
        self.assertEqual(query["status"], "published")
        self.assertEqual(update["$set"]["status"], "draft")
        self.assertEqual(update["$set"]["updated_at"], "timestamp")

    def test_create_article_preserves_structured_details(self):
        collection = MagicMock()
        collection.find_one.return_value = None
        article = WikiCreate(
            title="Mapa de Nébularis",
            slug="mapa-nebularis",
            category="Mapas",
            content="Un territorio por explorar.",
            status="published",
            details={"record_code": "WC-001", "legend": "Lago: azul", "gallery": ["https://example.com/map.png"]},
        )
        with patch("app.api.v1.admin.db", SimpleNamespace(wiki_articles=collection)):
            create_article(article, {"_id": "admin"})
        stored = collection.insert_one.call_args.args[0]
        self.assertEqual(stored["details"]["record_code"], "WC-001")
        self.assertEqual(stored["details"]["legend"], "Lago: azul")
        self.assertEqual(stored["details"]["gallery"], ["https://example.com/map.png"])

    def test_list_returns_content_and_details_for_published_and_legacy_articles(self):
        collection = MagicMock()
        collection.find.return_value.sort.return_value = [
            {"_id": "new", "title": "Mapa", "content": "Descripción", "details": {"legend": "Lago"}},
            {"_id": "old", "title": "Artículo anterior", "content": "Texto anterior"},
        ]
        with patch("app.api.v1.public.db", SimpleNamespace(wiki_articles=collection)):
            result = list_public_articles()
        collection.find.assert_called_once_with({"status": "published"})
        self.assertEqual(result["items"][0]["details"]["legend"], "Lago")
        self.assertEqual(result["items"][1]["content"], "Texto anterior")
        self.assertEqual(result["items"][1]["id"], "old")


if __name__ == "__main__":
    unittest.main()
