def visible_social_posts(user_id: str) -> dict:
    return {
        "$or": [
            {"privacy": "public"},
            {"privacy": {"$exists": False}},
            {"privacy": "private", "author_id": user_id},
        ]
    }
