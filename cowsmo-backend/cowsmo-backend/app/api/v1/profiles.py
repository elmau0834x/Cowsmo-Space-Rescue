from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from app.database.mongodb import db
from app.core.dependencies import get_current_user
from app.core.social_visibility import visible_social_posts
from app.schemas import ProfileUpdate
from app.core.profile_customization import PROFILE_BADGES, PROFILE_FRAMES
from app.core.social_reputation import ensure_reputation_initialized
from app.core.user_events import record_user_activity

router = APIRouter(prefix="/profiles", tags=["Perfiles"])


@router.get("/me")
def get_profile(user=Depends(get_current_user)):
    ensure_reputation_initialized(user["_id"])
    profile = db.profiles.find_one({"user_id": user["_id"]}, {"_id": 0})
    if not profile:
        raise HTTPException(404, "Perfil no encontrado")
    profile.setdefault("equipped_frame", "spring")
    profile.setdefault("featured_badges", [])
    profile.pop("society_points_initialized", None)
    profile["profile_frames"] = PROFILE_FRAMES
    unlocked = list(db.user_achievements.find(
        {"user_id": user["_id"]},
        {"_id": 0, "badge_id": 1, "unlocked_at": 1, "award_source": 1},
    ))
    badge_ids = {
        item.get("badge_id") for item in unlocked
        if item.get("award_source") == "server_verified" and item.get("badge_id") in PROFILE_BADGES
    }
    profile["unlocked_badges"] = [
        {**PROFILE_BADGES[badge_id], "unlocked_at": next((item.get("unlocked_at") for item in unlocked if item.get("badge_id") == badge_id), None)}
        for badge_id in badge_ids
    ]
    return profile


@router.get("/{profile_id}/preview", dependencies=[Depends(get_current_user)])
def get_profile_preview(profile_id: str):
    ensure_reputation_initialized(profile_id)
    profile = db.profiles.find_one(
        {"user_id": profile_id},
        {
            "_id": 0,
            "user_id": 1,
            "username": 1,
            "display_name": 1,
            "biography": 1,
            "avatar_url": 1,
            "society_points": 1,
            "equipped_frame": 1,
            "featured_badges": 1,
        },
    )
    if not profile:
        raise HTTPException(404, "Perfil no encontrado")
    profile.pop("society_points_initialized", None)
    profile.setdefault("equipped_frame", "spring")
    unlocked = {
        item.get("badge_id")
        for item in db.user_achievements.find(
            {"user_id": profile_id}, {"_id": 0, "badge_id": 1, "award_source": 1}
        )
        if item.get("award_source") == "server_verified"
    }
    profile["featured_badges"] = [
        PROFILE_BADGES[badge_id]
        for badge_id in profile.get("featured_badges", [])
        if badge_id in unlocked and badge_id in PROFILE_BADGES
    ]
    return profile


@router.patch("/me")
def update_profile(data: ProfileUpdate, user=Depends(get_current_user)):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(400, "No hay cambios para guardar")
    if "featured_badges" in changes:
        unlocked_ids = {
            item.get("badge_id")
            for item in db.user_achievements.find(
                {"user_id": user["_id"]}, {"_id": 0, "badge_id": 1, "award_source": 1}
            )
            if item.get("award_source") == "server_verified"
        }
        if not set(changes["featured_badges"]).issubset(unlocked_ids):
            raise HTTPException(403, "Solo puedes destacar insignias que hayas desbloqueado")
    now = datetime.now(timezone.utc)
    set_values = {"updated_at": now}
    for key, value in changes.items():
        if key in {"language", "theme", "notifications_enabled"}:
            set_values[f"preferences.{key}"] = value
        elif key.startswith("social_"):
            set_values[f"social_preferences.{key.removeprefix('social_')}"] = value
        else:
            set_values[key] = value
    result = db.profiles.update_one({"user_id": user["_id"]}, {"$set": set_values})
    if not result.matched_count:
        raise HTTPException(404, "Perfil no encontrado")
    field_labels = {
        "display_name": "nombre visible",
        "biography": "biografía",
        "avatar_url": "foto de perfil",
        "equipped_frame": "marco",
        "featured_badges": "insignias destacadas",
    }
    changed_fields = [field_labels[key] for key in changes if key in field_labels]
    if changed_fields:
        record_user_activity(
            user["_id"],
            "profile_updated",
            "Actualizaste tu perfil",
            f"Actualizaste: {', '.join(changed_fields)}.",
            reference_type="profile",
            reference_id=user["_id"],
            metadata={"fields": list(changes)},
        )
    return get_profile(user)


def _serialize_activity_post(post):
    return {
        "id": str(post["_id"]),
        "author_id": post.get("author_id"),
        "author": post.get("author_name", "Comunidad Cowsmo"),
        "avatar_url": post.get("author_avatar_url"),
        "zone": post["zone"],
        "privacy": post.get("privacy", "public"),
        "country": post["country"],
        "region": post["region"],
        "language": post["language"],
        "category": post["category"],
        "content": post["content"],
        "media_url": post.get("media_url"),
        "likes_count": post.get("likes_count", 0),
        "comments_count": post.get("comments_count", 0),
        "created_at": post["created_at"],
    }


@router.get("/me/social-activity")
def get_social_activity(
    section: Literal["posts", "likes", "favorites"] = Query(...),
    user=Depends(get_current_user),
):
    if section == "posts":
        posts = list(db.social_posts.find({"author_id": user["_id"], "status": "published"}).sort("created_at", -1).limit(100))
    elif section == "likes":
        likes = list(db.social_likes.find({"user_id": user["_id"]}).sort("created_at", -1).limit(100))
        post_ids = [item["post_id"] for item in likes]
        found = {post["_id"]: post for post in db.social_posts.find({"_id": {"$in": post_ids}, "status": "published", **visible_social_posts(user["_id"])})}
        posts = [found[post_id] for post_id in post_ids if post_id in found]
    else:
        favorites = list(db.favorites.find({"user_id": user["_id"], "target_type": "post"}).sort("created_at", -1).limit(100))
        post_ids = [item["target_id"] for item in favorites]
        found = {post["_id"]: post for post in db.social_posts.find({"_id": {"$in": post_ids}, "status": "published", **visible_social_posts(user["_id"])})}
        posts = [found[post_id] for post_id in post_ids if post_id in found]
    items = [_serialize_activity_post(post) for post in posts]
    return {"items": items, "total": len(items)}
