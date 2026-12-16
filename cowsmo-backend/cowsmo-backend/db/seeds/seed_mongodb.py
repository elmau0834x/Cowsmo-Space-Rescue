"""Seed de desarrollo para TODAS las colecciones MongoDB de Cowsmo.

Uso desde la raíz cowsmo-backend:
    python scripts/seed_mongodb_completo.py

Crea dos cuentas locales de demostración. Cambia sus contraseñas después de probar.
NO ejecutar en producción. Es idempotente: puede ejecutarse varias veces sin duplicar
los documentos que administra este script.
"""
from datetime import datetime, timedelta, timezone
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from app.core.config import settings
from app.core.security import hash_password
from scripts.seed_wiki import seed_wiki

NOW = datetime.now(timezone.utc)

# Cuentas exclusivamente para desarrollo local.
DEMO_USERS = [
    {
        "_id": "cowsmo-demo-player",
        "email": "jugador.demo@example.com",
        "password": "JugadorDemo2026!",
        "role": "user",
        "username": "jugador_demo",
        "display_name": "Jugador de prueba",
        "biography": "Cuenta local para probar Cowsmo: Space Rescue.",
    },
    {
        "_id": "cowsmo-demo-admin",
        "email": "admin.demo@example.com",
        "password": "AdminDemo2026!",
        "role": "admin",
        "username": "admin_demo",
        "display_name": "Administrador de prueba",
        "biography": "Cuenta administrativa local para pruebas.",
    },
]

ARTICLES = [
    {
        "_id": "cowsmo-wiki-inicio",
        "title": "Bienvenido a Cowsmo: Space Rescue",
        "slug": "bienvenido-a-cowsmo-space-rescue",
        "category": "Universo",
        "content": "Cowsmo: Space Rescue es una aventura de exploración, rescate y educación ambiental. Acompaña a Moo-ry en la recuperación de Nébularis y el rescate de sus amigos.",
        "status": "published", "author_id": "cowsmo-demo-admin",
    },
]

client = MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000, tz_aware=True)
client.admin.command("ping")
db = client[settings.mongodb_database]

# Índices usados por app/database/mongodb.py
indexes = {
    "users": [("email", {"unique": True})],
    "profiles": [("user_id", {"unique": True}), ("username", {"unique": True, "sparse": True})],
    "refresh_sessions": [("token_hash", {"unique": True}), ("user_id", {})],
    "devices": [([("user_id", 1), ("device_id", 1)], {"unique": True})],
    "game_progress": [([("user_id", 1), ("game_id", 1)], {"unique": True})],
    "game_scores": [("attempt_id", {"unique": True}), ([ ("user_id", 1), ("season_id", 1), ("level_id", 1)], {}), ([ ("validation_status", 1), ("season_id", 1)], {})],
    "user_achievements": [([("user_id", 1), ("achievement_id", 1)], {"unique": True})],
    "favorites": [([("user_id", 1), ("target_type", 1), ("target_id", 1)], {"unique": True})],
    "activity_history": [([("user_id", 1), ("created_at", -1)], {})],
    "notifications": [([("user_id", 1), ("read", 1), ("created_at", -1)], {})],
    "wiki_articles": [("slug", {"unique": True})],
}
for collection, specs in indexes.items():
    for keys, options in specs:
        db[collection].create_index(keys, **options)

# users + profiles
for u in DEMO_USERS:
    db.users.update_one(
        {"_id": u["_id"]},
        {"$setOnInsert": {
            "_id": u["_id"], "email": u["email"],
            "password_hash": hash_password(u["password"]),
            "role": u["role"], "status": "active", "email_verified": True,
            "created_at": NOW, "updated_at": NOW,
        }}, upsert=True,
    )
    db.profiles.update_one(
        {"user_id": u["_id"]},
        {"$setOnInsert": {
            "_id": f"profile-{u['_id']}", "user_id": u["_id"],
            "username": u["username"], "display_name": u["display_name"],
            "biography": u["biography"],
            "preferences": {"language": "es", "theme": "system", "notifications_enabled": True},
            "society_points": 0,
            "social_preferences": {"zone": "green", "country": "México", "region": "Yucatán", "language": "Español", "blocked_users": [], "interaction_notifications": True, "publication_privacy": "public", "content_filter": "standard"},
            "created_at": NOW, "updated_at": NOW,
        }}, upsert=True,
    )

# Wiki articles
for article in ARTICLES:
    article_doc = {**article, "created_at": NOW, "updated_at": NOW}
    db.wiki_articles.update_one({"_id": article["_id"]}, {"$setOnInsert": article_doc}, upsert=True)
seed_wiki(db.wiki_articles)

# Other collections receive linked sample documents for the demo player.
player = "cowsmo-demo-player"
admin = "cowsmo-demo-admin"
world = "cowsmo-world-nebularis"
levels = ["cowsmo-level-laboratory", "cowsmo-level-contaminated-lake", "cowsmo-level-central-base", "cowsmo-level-cowsmo1", "cowsmo-level-central-station"]

# refresh_sessions: revoked placeholder sessions (no usable plaintext token is stored).
db.refresh_sessions.update_one(
    {"_id": "seed-revoked-session-player"},
    {"$setOnInsert": {"_id": "seed-revoked-session-player", "user_id": player,
        "device_id": "seed-device-pwa", "device_name": "Navegador de prueba", "platform": "pwa",
        "token_hash": "seed-revoked-token-hash-player", "expires_at": NOW + timedelta(days=30),
        "revoked_at": NOW, "created_at": NOW}}, upsert=True)

# devices
db.devices.update_one(
    {"user_id": player, "device_id": "seed-device-pwa"},
    {"$setOnInsert": {"user_id": player, "device_id": "seed-device-pwa", "device_name": "Navegador de prueba", "platform": "pwa", "created_at": NOW, "last_seen_at": NOW}}, upsert=True)

# game_progress
db.game_progress.update_one(
    {"user_id": player, "game_id": "cowsmo_space_rescue"},
    {"$setOnInsert": {"user_id": player, "game_id": "cowsmo_space_rescue", "current_world_id": world,
        "current_level_id": levels[1], "completed_levels": [levels[0]], "total_play_time_seconds": 420,
        "version": 1, "updated_at": NOW}}, upsert=True)

# game_scores (season id must exist in the accompanying MySQL seed).
db.game_scores.update_one(
    {"attempt_id": "seed-attempt-player-level-1"},
    {"$setOnInsert": {"_id": "seed-score-player-level-1", "attempt_id": "seed-attempt-player-level-1",
        "user_id": player, "game_id": "cowsmo_space_rescue", "world_id": world,
        "level_id": levels[0], "season_id": "cowsmo-season-development-2026", "score": 850,
        "duration_seconds": 240, "platform": "unity_windows", "validation_status": "validated",
        "validated_at": NOW, "validated_by": admin, "played_at": NOW}}, upsert=True)
db.game_scores.update_one(
    {"attempt_id": "seed-attempt-player-level-2"},
    {"$setOnInsert": {"_id": "seed-score-player-level-2", "attempt_id": "seed-attempt-player-level-2",
        "user_id": player, "game_id": "cowsmo_space_rescue", "world_id": world,
        "level_id": levels[1], "season_id": "cowsmo-season-development-2026", "score": 620,
        "duration_seconds": 310, "platform": "unity_android", "validation_status": "pending",
        "played_at": NOW}}, upsert=True)

# user_achievements
db.user_achievements.update_one(
    {"user_id": player, "achievement_id": "cowsmo-ach-first-step"},
    {"$setOnInsert": {"user_id": player, "achievement_id": "cowsmo-ach-first-step", "unlocked_at": NOW}}, upsert=True)

# favorites: target IDs refer to MySQL catalog and wiki IDs above.
for fav_id, target_type, target_id in [
    ("seed-fav-article", "article", "cowsmo-wiki-inicio"),
    ("seed-fav-character", "character", "cowsmo-char-moory"),
    ("seed-fav-planet", "planet", "cowsmo-planet-verdalia"),
]:
    db.favorites.update_one(
        {"_id": f"{fav_id}-{player}"},
        {"$setOnInsert": {"_id": f"{fav_id}-{player}", "user_id": player,
            "target_type": target_type, "target_id": target_id, "created_at": NOW}}, upsert=True)

# activity_history
db.activity_history.update_one(
    {"_id": "seed-activity-player-welcome"},
    {"$setOnInsert": {"_id": "seed-activity-player-welcome", "user_id": player,
        "event_type": "account_created", "title": "Cuenta preparada",
        "description": "Se cargaron datos de demostración para Cowsmo.", "created_at": NOW}}, upsert=True)
db.activity_history.update_one(
    {"_id": "seed-activity-player-level"},
    {"$setOnInsert": {"_id": "seed-activity-player-level", "user_id": player,
        "event_type": "level_completed", "title": "Laboratorio completado",
        "description": "Se registró la finalización de prueba del primer nivel.", "created_at": NOW - timedelta(minutes=15)}}, upsert=True)

# notifications
db.notifications.update_one(
    {"_id": "seed-notification-player-welcome"},
    {"$setOnInsert": {"_id": "seed-notification-player-welcome", "user_id": player,
        "title": "Bienvenido a Cowsmo", "message": "Tu cuenta está lista para explorar Nébularis.",
        "read": False, "created_at": NOW}}, upsert=True)
db.notifications.update_one(
    {"_id": "seed-notification-player-score"},
    {"$setOnInsert": {"_id": "seed-notification-player-score", "user_id": player,
        "title": "Puntuación registrada", "message": "Tu segunda puntuación está pendiente de validación.",
        "read": True, "read_at": NOW, "created_at": NOW - timedelta(minutes=10)}}, upsert=True)

print(f"MongoDB '{settings.mongodb_database}': seed completado.")
print("Colecciones pobladas: " + ", ".join(indexes.keys()))
print("Cuentas locales de prueba:")
print("  Jugador: jugador.demo@example.com / JugadorDemo2026!")
print("  Admin:   admin.demo@example.com / AdminDemo2026!")
print("IMPORTANTE: credenciales solo para desarrollo local; cámbialas y no uses este seed en producción.")
print("Para comprobar documentos, revisa cada colección en MongoDB Compass.")
client.close()
