"""Seed de desarrollo para TODAS las colecciones MongoDB de Cowsmo.

Uso desde la raíz cowsmo-backend:
    python -m scripts.seed_mongodb

Crea dos cuentas locales de demostración. Cambia sus contraseñas después de probar.
NO ejecutar en producción. Es idempotente: puede ejecutarse varias veces sin duplicar
los documentos que administra este script.
"""
import base64
import struct
from datetime import datetime, timedelta, timezone
import unicodedata
import zlib
from pymongo import MongoClient, UpdateOne
from app.core.config import settings
from app.core.security import hash_password
from app.core.social_locations import SOCIAL_LOCATIONS, build_location_seed_posts
from scripts.seed_wiki import seed_wiki

NOW = datetime.now(timezone.utc)


def _normalize_location(value):
    normalized = unicodedata.normalize("NFKD", value)
    without_accents = "".join(
        character for character in normalized
        if not unicodedata.combining(character)
    )
    return without_accents.casefold()


def _png_chunk(name, data):
    checksum = zlib.crc32(name + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + name + data + struct.pack(">I", checksum)


def _demo_avatar_data_uri(index):
    palettes = [
        ((247, 215, 187), (197, 128, 83), (57, 42, 38), (62, 145, 137)),
        ((205, 230, 238), (120, 76, 52), (36, 36, 42), (212, 133, 72)),
        ((227, 216, 245), (222, 174, 133), (88, 55, 37), (96, 123, 191)),
        ((247, 227, 173), (151, 94, 60), (53, 39, 31), (188, 94, 105)),
        ((205, 230, 197), (184, 127, 91), (47, 42, 39), (81, 139, 102)),
        ((235, 209, 218), (235, 190, 149), (111, 69, 49), (83, 123, 167)),
        ((202, 220, 244), (130, 87, 62), (45, 37, 34), (175, 111, 156)),
    ]
    background, skin, hair, shirt = palettes[index % len(palettes)]
    width = height = 96
    pixels = bytearray(background * (width * height))

    def paint(x, y, color):
        if 0 <= x < width and 0 <= y < height:
            offset = (y * width + x) * 3
            pixels[offset:offset + 3] = bytes(color)

    def oval_contains(x, y, center_x, center_y, radius_x, radius_y):
        return ((x - center_x) / radius_x) ** 2 + ((y - center_y) / radius_y) ** 2 <= 1

    for y in range(28, 96):
        for x in range(width):
            if y >= 62 and abs(x - 48) <= (y - 43) * 1.15:
                paint(x, y, shirt)
    for y in range(14, 64):
        for x in range(22, 75):
            if oval_contains(x, y, 48, 39, 23, 27):
                paint(x, y, hair)
    for y in range(17, 64):
        for x in range(25, 72):
            if oval_contains(x, y, 48, 40, 18, 23):
                paint(x, y, skin)
    for y in range(16, 40):
        for x in range(24, 73):
            if oval_contains(x, y, 48, 31, 23, 20) and (y < 33 or abs(x - 48) < 15):
                paint(x, y, hair)
    for x in (40, 56):
        paint(x, 43, (42, 35, 33))
        paint(x, 44, (42, 35, 33))
    for x in range(43, 54):
        if 49 <= x <= 52:
            paint(x, 54, (132, 65, 67))
        else:
            paint(x, 53, (132, 65, 67))
    raw_pixels = b"".join(
        b"\x00" + bytes(pixels[row * width * 3:(row + 1) * width * 3])
        for row in range(height)
    )
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(raw_pixels))
        + _png_chunk(b"IEND", b"")
    )
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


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

DEMO_PLAYERS = [
    {
        "_id": "cowsmo-test-player-01", "email": "valeria.rios.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "valeria_rios_demo",
        "display_name": "Valeria Ríos",
        "biography": "Me gustan los juegos de aventura y las ideas para cuidar el planeta. Estoy recorriendo Cowsmo nivel por nivel.",
        "country": "México", "region": "Yucatán", "language": "Español",
        "equipped_frame": "spring", "society_points": 100,
    },
    {
        "_id": "cowsmo-test-player-02", "email": "mateo.cardenas.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "mateo_cardenas_demo",
        "display_name": "Mateo Cárdenas",
        "biography": "Disfruto compartir estrategias de juego, retos y pequeños proyectos para reutilizar materiales.",
        "country": "Colombia", "region": "Antioquia", "language": "Español",
        "equipped_frame": "summer", "society_points": 104,
    },
    {
        "_id": "cowsmo-test-player-03", "email": "camila.torres.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "camila_torres_demo",
        "display_name": "Camila Torres",
        "biography": "Exploro cada nivel con calma, observo los detalles y luego comparto la ruta que mejor me funcionó.",
        "country": "Chile", "region": "Valparaíso", "language": "Español",
        "equipped_frame": "autumn", "society_points": 108,
    },
    {
        "_id": "cowsmo-test-player-04", "email": "tomas.ferrer.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "tomas_ferrer_demo",
        "display_name": "Tomás Ferrer",
        "biography": "Me interesan los desafíos cooperativos, las rutas alternativas y las misiones de rescate.",
        "country": "Argentina", "region": "Córdoba", "language": "Español",
        "equipped_frame": "winter", "society_points": 112,
    },
    {
        "_id": "cowsmo-test-player-05", "email": "lucia.quispe.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "lucia_quispe_demo",
        "display_name": "Lucía Quispe",
        "biography": "Me encanta descubrir cómo funcionan los niveles y proponer ideas para restaurar Nébularis.",
        "country": "Perú", "region": "Cusco", "language": "Español",
        "equipped_frame": "spring", "society_points": 116,
    },
    {
        "_id": "cowsmo-test-player-06", "email": "emilia.santos.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "emilia_santos_demo",
        "display_name": "Emilia Santos",
        "biography": "Juego en español e inglés, comparto consejos y disfruto resolver cada reto paso a paso.",
        "country": "España", "region": "Comunidad de Madrid", "language": "English",
        "equipped_frame": "summer", "society_points": 120,
    },
    {
        "_id": "cowsmo-test-player-07", "email": "nicolas.ribeiro.demo@example.com",
        "password": "JugadorDemo2026!", "role": "user", "username": "nicolas_ribeiro_demo",
        "display_name": "Nicolás Ribeiro",
        "biography": "Me gustan los videojuegos de plataformas y compartir ideas para superar los niveles más difíciles.",
        "country": "Brasil", "region": "São Paulo", "language": "Español",
        "equipped_frame": "autumn", "society_points": 100,
    },
]
for avatar_index, demo_player in enumerate(DEMO_PLAYERS):
    demo_player["avatar_url"] = _demo_avatar_data_uri(avatar_index)
    if demo_player["region"] not in SOCIAL_LOCATIONS.get(demo_player["country"], []):
        raise ValueError(f"Ubicación inválida para el perfil de prueba {demo_player['username']}")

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

SOCIAL_POSTS = [
    {
        "_id": "seed-social-green-water",
        "zone": "green",
        "country": "México",
        "region": "Yucatán",
        "language": "Español",
        "category": "Cuidado del agua",
        "content": "En casa usamos un vaso al cepillarnos y cerramos la llave mientras nos enjabonamos. Pequeños hábitos ayudan a cuidar el agua.",
        "days_ago": 1,
    },
    {
        "_id": "seed-social-green-reuse",
        "zone": "green",
        "country": "Colombia",
        "region": "Antioquia",
        "language": "Español",
        "category": "Reutilización",
        "content": "Con cajas limpias hicimos organizadores para semillas. Antes de reutilizar, revisamos que el cartón estuviera seco.",
        "days_ago": 2,
    },
    {
        "_id": "seed-social-green-pollinators",
        "zone": "green",
        "country": "México",
        "region": "Jalisco",
        "language": "Español",
        "category": "Flora y fauna",
        "content": "¿Qué flores nativas visitan los polinizadores de tu región? Dibujamos lo que observamos y dejamos una parte del jardín para ellos.",
        "days_ago": 3,
    },
    {
        "_id": "seed-social-green-energy",
        "zone": "green",
        "country": "Chile",
        "region": "Valparaíso",
        "language": "Español",
        "category": "Energía limpia",
        "content": "En el taller dibujamos cómo el viento puede generar energía y conversamos sobre formas de usarla responsablemente.",
        "days_ago": 5,
    },
    {
        "_id": "seed-social-blue-route",
        "zone": "blue",
        "country": "México",
        "region": "Yucatán",
        "language": "Español",
        "category": "Estrategias de juego",
        "content": "En Cowsmo practiqué los saltos de este nivel y anoté qué ruta me ayudó a recoger más estrellas.",
        "days_ago": 1,
    },
    {
        "_id": "seed-social-blue-challenge",
        "zone": "blue",
        "country": "Colombia",
        "region": "Antioquia",
        "language": "Español",
        "category": "Niveles y desafíos",
        "content": "Reto amistoso de Cowsmo: completa el nivel sin perder estrellas. ¿Qué estrategia probarías primero?",
        "days_ago": 2,
    },
    {
        "_id": "seed-social-blue-exploration",
        "zone": "blue",
        "country": "Chile",
        "region": "Valparaíso",
        "language": "Español",
        "category": "Consejos de juego",
        "content": "Consejo para Cowsmo: revisa las esquinas del nivel, compara las rutas y busca plataformas que faciliten el siguiente salto.",
        "days_ago": 4,
    },
    {
        "_id": "seed-social-blue-team",
        "zone": "blue",
        "country": "Chile",
        "region": "Valparaíso",
        "language": "English",
        "category": "Gaming experiences",
        "content": "In Cowsmo, I practice each level before trying to beat my score. Which part would you replay to improve your time?",
        "days_ago": 6,
    },
]

DEMO_PLAYER_POSTS = [
    {
        "_id": "seed-social-demo-player-green-yucatan",
        "zone": "green",
        "country": "México",
        "region": "Yucatán",
        "language": "Español",
        "category": "Cuidado del entorno",
        "content": "Hoy aprovechamos materiales limpios para organizar las semillas del jardín. ¿Qué reutilizas en casa para cuidar tus plantas?",
        "days_ago": 1,
    },
    {
        "_id": "seed-social-demo-player-blue-route",
        "zone": "blue",
        "country": "México",
        "region": "Yucatán",
        "language": "Español",
        "category": "Estrategia de juego",
        "content": "En Cowsmo estoy practicando los saltos antes de avanzar. Encontré una ruta que me ayuda a recoger las estrellas sin perder tiempo.",
        "days_ago": 2,
    },
    {
        "_id": "seed-social-demo-player-blue-challenge",
        "zone": "blue",
        "country": "México",
        "region": "Yucatán",
        "language": "Español",
        "category": "Desafío de nivel",
        "content": "Reto amistoso: ¿puedes completar el siguiente nivel de Cowsmo sin dejar estrellas atrás? Comparte qué camino te funcionó.",
        "days_ago": 4,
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
    "game_scores": [
        ("attempt_id", {"unique": True}),
        ([("user_id", 1), ("season_id", 1), ("level_id", 1)], {}),
        ([("validation_status", 1), ("season_id", 1)], {}),
        ([("validation_status", 1), ("level_id", 1)], {}),
    ],
    "user_achievements": [([("user_id", 1), ("achievement_id", 1)], {"unique": True})],
    "favorites": [([("user_id", 1), ("target_type", 1), ("target_id", 1)], {"unique": True})],
    "activity_history": [([("user_id", 1), ("created_at", -1)], {})],
    "notifications": [([("user_id", 1), ("read", 1), ("created_at", -1)], {})],
    "wiki_articles": [("slug", {"unique": True})],
    "social_posts": [([("status", 1), ("zone", 1), ("created_at", -1)], {})],
    "social_reputation_logs": [
        ([("created_at", -1)], {}),
        ([("user_id", 1), ("created_at", -1)], {}),
        ("event_key", {"unique": True, "sparse": True}),
    ],
    "social_comments": [([("post_id", 1), ("created_at", 1)], {}), ([("post_id", 1), ("parent_comment_id", 1), ("created_at", 1)], {})],
    "social_likes": [([("user_id", 1), ("post_id", 1)], {"unique": True}), ([("user_id", 1), ("created_at", -1)], {})],
    "hidden_social_items": [([("user_id", 1), ("target_type", 1), ("target_id", 1)], {"unique": True})],
    "social_reports": [([("reporter_id", 1), ("target_type", 1), ("target_id", 1)], {"unique": True})],
}
for collection, specs in indexes.items():
    for keys, options in specs:
        db[collection].create_index(keys, **options)

# users + profiles
db.profiles.update_many(
    {"society_points_initialized": {"$ne": True}},
    {"$set": {"society_points": 100, "society_points_initialized": True}},
)
all_demo_users = DEMO_USERS + DEMO_PLAYERS
for u in all_demo_users:
    db.users.update_one(
        {"_id": u["_id"]},
        {"$setOnInsert": {
            "_id": u["_id"], "email": u["email"],
            "password_hash": hash_password(u["password"]),
            "role": u["role"], "status": "active", "email_verified": True,
            "is_demo": True,
            "created_at": NOW, "updated_at": NOW,
        }}, upsert=True,
    )
    location = u.get("country", "México")
    region = u.get("region", "Yucatán")
    language = u.get("language", "Español")
    db.profiles.update_one(
        {"user_id": u["_id"]},
        {"$set": {
            "username": u["username"],
            "display_name": u["display_name"],
            "biography": u["biography"],
            "avatar_url": u.get("avatar_url"),
            "preferences": {
                "language": "en" if language == "English" else "es",
                "theme": "system",
                "notifications_enabled": True,
            },
            "society_points": u.get("society_points", 100),
            "society_points_initialized": True,
            "social_preferences": {
                "zone": u.get("social_zone", "green"),
                "country": location,
                "region": region,
                "language": language,
                "blocked_users": [],
                "interaction_notifications": True,
                "publication_privacy": "public",
                "content_filter": "standard",
            },
            "equipped_frame": u.get("equipped_frame", "spring"),
            "featured_badges": ["first_steps", "hidden_champion"] if u["role"] == "user" else [],
            "is_demo": True,
            "updated_at": NOW,
        }, "$setOnInsert": {
            "_id": f"profile-{u['_id']}", "user_id": u["_id"],
            "created_at": NOW,
        }}, upsert=True,
    )

# Published, fictitious community examples for local development.
all_social_seed_posts = SOCIAL_POSTS + build_location_seed_posts()
for sample in all_social_seed_posts:
    post = {
        **sample,
        "author_id": "cowsmo-demo-player",
        "author_name": "Jugador de prueba",
        "author_avatar_url": None,
        "media_url": None,
        "likes_count": 0,
        "comments_count": 0,
        "status": "published",
        "created_at": NOW - timedelta(days=sample["days_ago"]),
        "updated_at": NOW - timedelta(days=sample["days_ago"]),
    }
    post.pop("days_ago")
    db.social_posts.update_one(
        {"_id": post["_id"]},
        {
            "$set": {
                "content": post["content"],
                "category": post["category"],
                "language": post["language"],
            },
            "$setOnInsert": {
                key: value
                for key, value in post.items()
                if key not in {"content", "category", "language"}
            },
        },
        upsert=True,
    )

demo_posts = []
for sample_index, sample in enumerate(all_social_seed_posts):
    author = DEMO_PLAYERS[sample_index % len(DEMO_PLAYERS)]
    content = sample["content"]
    if sample["_id"].startswith("seed-social-location-"):
        content = content.replace(sample["region"], author["region"]).replace(
            sample["country"], author["country"]
        )
        if sample["language"] == "English":
            content += f" Community example inspired by {sample['region']}, {sample['country']}."
        else:
            content += f" Ejemplo comunitario inspirado en {sample['region']}, {sample['country']}."
    db.social_posts.update_one(
        {"_id": sample["_id"]},
        {"$set": {
            "content": content,
            "category": sample["category"],
            "language": sample["language"],
            "country": author["country"],
            "region": author["region"],
            "author_id": author["_id"],
            "author_name": author["display_name"],
            "author_avatar_url": author["avatar_url"],
            "is_demo": True,
            "demo_original_location": {
                "country": sample["country"],
                "region": sample["region"],
            },
        }},
    )
    demo_posts.append({
        "_id": sample["_id"],
        "author_id": author["_id"],
        "zone": sample["zone"],
        "language": sample["language"],
        "country": author["country"],
        "region": author["region"],
        "created_at": NOW - timedelta(days=sample["days_ago"]),
    })

demo_player_ids = [demo_player["_id"] for demo_player in DEMO_PLAYERS]
legacy_demo_posts = db.social_posts.find({
    "_id": {"$not": {"$regex": "^seed-social-"}},
    "status": "published",
    "$or": [
        {"author_id": "cowsmo-demo-player"},
        {"is_demo": True, "author_id": {"$in": demo_player_ids}},
    ],
})
for legacy_post in legacy_demo_posts:
    author = next((
        demo_player for demo_player in DEMO_PLAYERS
        if _normalize_location(legacy_post.get("country", ""))
        == _normalize_location(demo_player["country"])
        and _normalize_location(legacy_post.get("region", ""))
        == _normalize_location(demo_player["region"])
    ), None)
    if author is None:
        continue
    update_fields = {
        "country": author["country"],
        "region": author["region"],
        "author_id": author["_id"],
        "author_name": author["display_name"],
        "author_avatar_url": author["avatar_url"],
        "is_demo": True,
    }
    if "demo_original_location" not in legacy_post:
        update_fields["demo_original_location"] = {
            "country": legacy_post.get("country"),
            "region": legacy_post.get("region"),
        }
    db.social_posts.update_one(
        {"_id": legacy_post["_id"]},
        {"$set": update_fields},
    )
    demo_posts.append({
        "_id": legacy_post["_id"],
        "author_id": author["_id"],
        "zone": legacy_post.get("zone", "green"),
        "language": legacy_post.get("language", "Español"),
        "country": author["country"],
        "region": author["region"],
        "created_at": legacy_post["created_at"],
    })

demo_author = DEMO_USERS[0]
demo_author_profile = db.profiles.find_one({"user_id": demo_author["_id"]})
for sample in DEMO_PLAYER_POSTS:
    created_at = NOW - timedelta(days=sample["days_ago"])
    db.social_posts.update_one(
        {"_id": sample["_id"]},
        {"$set": {
            "zone": sample["zone"],
            "country": sample["country"],
            "region": sample["region"],
            "language": sample["language"],
            "category": sample["category"],
            "content": sample["content"],
            "media_url": None,
            "status": "published",
            "author_id": demo_author["_id"],
            "author_name": demo_author["display_name"],
            "author_avatar_url": demo_author_profile.get("avatar_url"),
            "is_demo": True,
            "moderation_censored": False,
        }, "$setOnInsert": {
            "created_at": created_at,
            "updated_at": created_at,
        }},
        upsert=True,
    )
    demo_posts.append({
        "_id": sample["_id"],
        "author_id": demo_author["_id"],
        "zone": sample["zone"],
        "language": sample["language"],
        "country": sample["country"],
        "region": sample["region"],
        "created_at": created_at,
    })

comment_texts = {
    ("green", "Español"): [
        "¡Qué buena idea! Voy a probarla esta semana y luego cuento cómo me fue.",
        "Me gusta el consejo. ¿Qué materiales usaron para empezar?",
        "También lo intenté en casa y fue más fácil de lo que pensaba.",
    ],
    ("green", "English"): [
        "Great idea! I will try it this week and share how it goes.",
        "I like this tip. What materials did you use to get started?",
        "I tried this at home too, and it was easier than I expected.",
    ],
    ("blue", "Español"): [
        "Buena estrategia; la probaré en mi próxima partida de Cowsmo.",
        "¿En qué parte del nivel encontraste esa ruta alternativa?",
        "Practiqué ese salto y por fin pude avanzar. ¡Gracias por el consejo!",
    ],
    ("blue", "English"): [
        "Nice strategy; I will try it in my next Cowsmo game.",
        "Which part of the level helped you find that alternate route?",
        "I practiced that jump and finally made it through. Thanks for the tip!",
    ],
}
reply_texts = {
    ("green", "Español"): "¡Gracias por comentar! Si lo pruebas, comparte qué resultado obtuviste.",
    ("green", "English"): "Thanks for sharing! Let us know how it works when you try it.",
    ("blue", "Español"): "¡Gracias! Después de jugar te cuento si esa ruta también me funcionó.",
    ("blue", "English"): "Thanks! I will let you know if that route works for me after playing.",
}
seed_post_ids = [post["_id"] for post in demo_posts]
db.social_likes.delete_many({
    "post_id": {"$in": seed_post_ids},
    "user_id": {"$in": demo_player_ids},
})
db.social_comments.delete_many({
    "post_id": {"$in": seed_post_ids},
    "author_id": {"$in": demo_player_ids},
})
likes_by_post = {
    item["_id"]: item["count"]
    for item in db.social_likes.aggregate([
        {"$match": {"post_id": {"$in": seed_post_ids}}},
        {"$group": {"_id": "$post_id", "count": {"$sum": 1}}},
    ])
}
comments_by_post = {
    item["_id"]: item["count"]
    for item in db.social_comments.aggregate([
        {"$match": {"post_id": {"$in": seed_post_ids}, "status": "published"}},
        {"$group": {"_id": "$post_id", "count": {"$sum": 1}}},
    ])
}
db.social_posts.bulk_write([
    UpdateOne(
        {"_id": post["_id"]},
        {"$set": {
            "likes_count": likes_by_post.get(post["_id"], 0),
            "comments_count": comments_by_post.get(post["_id"], 0),
        }},
    )
    for post in demo_posts
])

for post_index, post in enumerate(demo_posts):
    author_id = post["author_id"]
    other_players = [
        demo_player for demo_player in DEMO_PLAYERS
        if demo_player["_id"] != author_id
    ]
    for offset in range(2):
        liker = other_players[(post_index + offset * 3) % len(other_players)]
        db.social_likes.insert_one({
            "_id": f"seed-like-{post['_id']}-{liker['_id']}",
            "user_id": liker["_id"],
            "post_id": post["_id"],
            "created_at": post["created_at"] + timedelta(minutes=offset + 1),
        })
        db.social_posts.update_one({"_id": post["_id"]}, {"$inc": {"likes_count": 1}})

    root_author = other_players[(post_index + 3) % len(other_players)]
    reply_author = other_players[(post_index + 4) % len(other_players)]
    language = post["language"]
    zone = post["zone"]
    root_id = f"seed-comment-root-{post['_id']}"
    root_comment = {
        "_id": root_id,
        "post_id": post["_id"],
        "parent_comment_id": None,
        "author_id": root_author["_id"],
        "author_name": root_author["display_name"],
        "author_avatar_url": root_author["avatar_url"],
        "text": comment_texts[(zone, language)][post_index % 3],
        "moderation_censored": False,
        "status": "published",
        "created_at": post["created_at"] + timedelta(minutes=10),
        "updated_at": post["created_at"] + timedelta(minutes=10),
        "is_demo": True,
    }
    db.social_comments.insert_one(root_comment)
    db.social_posts.update_one({"_id": post["_id"]}, {"$inc": {"comments_count": 1}})

    if post_index % 3 == 0:
        reply_id = f"seed-comment-reply-{post['_id']}"
        reply_comment = {
            "_id": reply_id,
            "post_id": post["_id"],
            "parent_comment_id": root_id,
            "author_id": reply_author["_id"],
            "author_name": reply_author["display_name"],
            "author_avatar_url": reply_author["avatar_url"],
            "text": reply_texts[(zone, language)],
            "moderation_censored": False,
            "status": "published",
            "created_at": post["created_at"] + timedelta(minutes=20),
            "updated_at": post["created_at"] + timedelta(minutes=20),
            "is_demo": True,
        }
        db.social_comments.insert_one(reply_comment)
        db.social_posts.update_one({"_id": post["_id"]}, {"$inc": {"comments_count": 1}})

# Wiki articles
for article in ARTICLES:
    article_doc = {**article, "created_at": NOW, "updated_at": NOW}
    db.wiki_articles.update_one({"_id": article["_id"]}, {"$setOnInsert": article_doc}, upsert=True)
seed_wiki(db.wiki_articles)

# Other collections receive linked sample documents for the demo player.
player = "cowsmo-demo-player"
admin = "cowsmo-demo-admin"
db.profiles.update_one(
    {"user_id": player, "equipped_frame": {"$exists": False}},
    {"$set": {"equipped_frame": "spring"}},
)
db.profiles.update_one(
    {"user_id": player, "featured_badges": {"$exists": False}},
    {"$set": {"featured_badges": ["first_steps", "hidden_champion"]}},
)
world = "cowsmo-world-nebularis"
levels = [
    "cowsmo-level-laboratory",
    "cowsmo-level-contaminated-lake",
    "cowsmo-level-central-base",
    "cowsmo-level-cowsmo1",
    "cowsmo-level-central-station",
    "cowsmo-level-build-cowsmo-1",
    "cowsmo-level-rescue-nebularis",
]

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
for demo_player in DEMO_PLAYERS:
    db.game_progress.update_one(
        {"user_id": demo_player["_id"], "game_id": "cowsmo_space_rescue"},
        {"$set": {
            "current_world_id": world,
            "current_level_id": levels[-1],
            "completed_levels": levels,
            "total_play_time_seconds": 7 * 240,
            "version": 1,
            "updated_at": NOW,
        }, "$setOnInsert": {
            "user_id": demo_player["_id"],
            "game_id": "cowsmo_space_rescue",
            "created_at": NOW,
        }}, upsert=True,
    )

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
for level_index, level_id in enumerate(levels):
    for player_index, demo_player in enumerate(DEMO_PLAYERS):
        position = ((player_index - level_index) % len(DEMO_PLAYERS)) + 1
        score = 2000 - (position - 1) * 100 + (len(DEMO_PLAYERS) - player_index) * 5 + level_index
        attempt_id = f"seed-attempt-{demo_player['_id']}-level-{level_index + 1}"
        score_document = {
            "_id": f"seed-score-{demo_player['_id']}-level-{level_index + 1}",
            "attempt_id": attempt_id,
            "user_id": demo_player["_id"],
            "game_id": "cowsmo_space_rescue",
            "world_id": world,
            "level_id": level_id,
            "season_id": "cowsmo-season-development-2026",
            "score": score,
            "duration_seconds": 180 + position * 12 + player_index,
            "platform": "unity_windows" if player_index % 2 == 0 else "unity_android",
            "validation_status": "validated",
            "validated_at": NOW,
            "validated_by": admin,
            "played_at": NOW - timedelta(days=level_index + player_index + 1),
            "is_demo": True,
        }
        db.game_scores.update_one(
            {"attempt_id": attempt_id},
            {
                "$set": {key: value for key, value in score_document.items() if key != "_id"},
                "$setOnInsert": {"_id": score_document["_id"]},
            },
            upsert=True,
        )

# user_achievements
db.user_achievements.update_one(
    {"user_id": player, "achievement_id": "cowsmo-ach-first-step"},
    {"$set": {"badge_id": "first_steps", "name": "Inicio de juego", "description": "Completaste tu primera etapa en Cowsmo."},
     "$setOnInsert": {"user_id": player, "achievement_id": "cowsmo-ach-first-step", "unlocked_at": NOW}}, upsert=True)
db.user_achievements.update_one(
    {"user_id": player, "achievement_id": "cowsmo-ach-hidden-champion"},
    {"$set": {"badge_id": "hidden_champion", "name": "Logro oculto", "description": "Descubriste un desafío difícil de encontrar."},
     "$setOnInsert": {"user_id": player, "achievement_id": "cowsmo-ach-hidden-champion", "unlocked_at": NOW}}, upsert=True)
for demo_player in DEMO_PLAYERS:
    for achievement_id, badge_id, name, description in [
        ("cowsmo-ach-first-step", "first_steps", "Inicio de juego", "Completaste tu primera etapa en Cowsmo."),
        ("cowsmo-ach-hidden-champion", "hidden_champion", "Logro oculto", "Descubriste un desafío difícil de encontrar."),
    ]:
        db.user_achievements.update_one(
            {"user_id": demo_player["_id"], "achievement_id": achievement_id},
            {
                "$set": {
                    "badge_id": badge_id,
                    "name": name,
                    "description": description,
                },
                "$setOnInsert": {
                    "user_id": demo_player["_id"],
                    "achievement_id": achievement_id,
                    "unlocked_at": NOW,
                },
            },
            upsert=True,
        )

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
print(f"Publicaciones de Social disponibles: {db.social_posts.count_documents({'_id': {'$in': seed_post_ids}})}")
print("Cuentas locales de prueba:")
print("  Jugador: jugador.demo@example.com / JugadorDemo2026!")
for demo_player in DEMO_PLAYERS:
    print(f"  {demo_player['display_name']}: {demo_player['email']} / {demo_player['password']}")
print("  Admin:   admin.demo@example.com / AdminDemo2026!")
print("IMPORTANTE: credenciales solo para desarrollo local; cámbialas y no uses este seed en producción.")
print("Para comprobar documentos, revisa cada colección en MongoDB Compass.")
client.close()
