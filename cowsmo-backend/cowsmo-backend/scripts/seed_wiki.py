"""Inserta la Wiki editorial y despublica fichas demo heredadas que la duplican."""
import json
from datetime import datetime, timezone
from pathlib import Path

from pymongo import MongoClient

from app.core.config import settings


DATA_PATH = Path(__file__).resolve().parents[1] / "db" / "seeds" / "wiki_cowsmo.json"
LEGACY_DUPLICATE_ARTICLE_IDS = (
    "cowsmo-wiki-moory",
    "cowsmo-wiki-nebularis",
    "cowsmo-wiki-verdalia",
    "cowsmo-wiki-malkor-veyra",
)


def load_articles():
    with DATA_PATH.open(encoding="utf-8") as source:
        return json.load(source)


def unpublish_legacy_duplicate_articles(collection, updated_at):
    result = collection.update_many(
        {
            "_id": {"$in": LEGACY_DUPLICATE_ARTICLE_IDS},
            "author_id": "cowsmo-demo-admin",
            "status": "published",
        },
        {"$set": {"status": "draft", "updated_at": updated_at}},
    )
    return result.modified_count


def seed_wiki(collection):
    now = datetime.now(timezone.utc)
    inserted = 0
    for article in load_articles():
        document = {**article, "created_at": now, "updated_at": now}
        result = collection.update_one(
            {"_id": article["_id"]},
            {"$setOnInsert": document},
            upsert=True,
        )
        inserted += int(result.upserted_id is not None)
    unpublish_legacy_duplicate_articles(collection, now)
    return inserted


def main():
    client = MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000, tz_aware=True)
    try:
        client.admin.command("ping")
        inserted = seed_wiki(client[settings.mongodb_database].wiki_articles)
        print(f"Wiki: {inserted} fichas insertadas; los artículos existentes se conservaron.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
