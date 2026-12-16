from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError
from app.core.config import settings

client = MongoClient(
    settings.mongodb_uri,
    serverSelectionTimeoutMS=3000,
    connectTimeoutMS=3000,
    socketTimeoutMS=10000,
    tz_aware=True,
)
db = client[settings.mongodb_database]


def check_mongodb() -> bool:
    client.admin.command("ping")
    return True


def create_indexes() -> None:
    db.rate_limit_buckets.create_index("expires_at", expireAfterSeconds=0)
    db.users.create_index("email", unique=True)
    db.users.create_index("email_verification.token_hash", unique=True, sparse=True)
    db.users.create_index("password_reset.token_hash", unique=True, sparse=True)
    db.profiles.create_index("user_id", unique=True)
    db.profiles.create_index("username", unique=True, sparse=True)
    db.refresh_sessions.create_index("token_hash", unique=True)
    db.refresh_sessions.create_index("user_id")
    db.devices.create_index([("user_id", ASCENDING), ("device_id", ASCENDING)], unique=True)
    db.game_progress.create_index([("user_id", ASCENDING), ("game_id", ASCENDING)], unique=True)
    db.game_scores.create_index("attempt_id", unique=True)
    db.game_scores.create_index([("user_id", ASCENDING), ("season_id", ASCENDING), ("level_id", ASCENDING)])
    db.game_scores.create_index([("validation_status", ASCENDING), ("season_id", ASCENDING)])
    db.game_scores.create_index([("validation_status", ASCENDING), ("level_id", ASCENDING)])
    db.user_achievements.create_index([("user_id", ASCENDING), ("achievement_id", ASCENDING)], unique=True)
    db.favorites.create_index([("user_id", ASCENDING), ("target_type", ASCENDING), ("target_id", ASCENDING)], unique=True)
    db.activity_history.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.notifications.create_index([("user_id", ASCENDING), ("read", ASCENDING), ("created_at", DESCENDING)])
    db.wiki_articles.create_index("slug", unique=True)
    db.social_posts.create_index([("status", ASCENDING), ("zone", ASCENDING), ("created_at", DESCENDING)])
    db.social_reputation_logs.create_index([("created_at", DESCENDING)])
    db.social_reputation_logs.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.social_reputation_logs.create_index("event_key", unique=True, sparse=True)
    db.social_comments.create_index([("post_id", ASCENDING), ("created_at", ASCENDING)])
    db.social_comments.create_index([("post_id", ASCENDING), ("parent_comment_id", ASCENDING), ("created_at", ASCENDING)])
    db.social_likes.create_index([("user_id", ASCENDING), ("post_id", ASCENDING)], unique=True)
    db.social_likes.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.hidden_social_items.create_index([("user_id", ASCENDING), ("target_type", ASCENDING), ("target_id", ASCENDING)], unique=True)
    db.social_reports.create_index([("reporter_id", ASCENDING), ("target_type", ASCENDING), ("target_id", ASCENDING)], unique=True)


def check_rate_limiter_storage() -> bool:
    key = settings.rate_limit_hmac_key
    if not key or len(key.encode("utf-8")) < 32:
        raise RuntimeError("Rate limiter key is not configured")

    from app.core.rate_limiter import _policies
    _policies()

    has_ttl_index = any(
        dict(index.get("key", {})) == {"expires_at": 1}
        and index.get("expireAfterSeconds") == 0
        for index in db.rate_limit_buckets.list_indexes()
    )
    if not has_ttl_index:
        raise RuntimeError("Rate limiter TTL index is not ready")

    from datetime import datetime, timedelta, timezone
    db.rate_limit_buckets.find_one_and_update(
        {"_id": "_health:rate-limiter"},
        {"$set": {
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=2),
            "checked_at": datetime.now(timezone.utc),
        }},
        upsert=True,
        maxTimeMS=2000,
    )
    return True
