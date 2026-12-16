from datetime import datetime, timezone
from uuid import uuid4
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from app.database.mongodb import db
from app.core.dependencies import get_current_user
from app.schemas import FavoriteCreate, SocialCommentCreate, SocialHideCreate, SocialPostCreate, SocialPostUpdate, SocialReportCreate
from app.core.content_moderation import censor_text
from app.core.dependencies import require_roles
from app.core.social_reputation import ensure_reputation_initialized, penalize_reputation, reward_reputation_point
from app.core.social_locations import SOCIAL_LOCATIONS
from app.core.social_visibility import visible_social_posts
from app.core.user_events import create_notification, record_user_activity
from app.core.websocket_manager import connection_manager
from app.database.mysql import engine
from sqlalchemy import text

router = APIRouter(tags=["Actividad y comunidad"])


@router.get("/social/locations")
def list_social_locations():
    return {
        "countries": [
            {"name": country, "regions": regions}
            for country, regions in SOCIAL_LOCATIONS.items()
        ]
    }


def serialize_social_post(post, liked_by_user=False):
    return {
        "id": str(post["_id"]),
        "author_id": post.get("author_id"),
        "zone": post["zone"],
        "privacy": post.get("privacy", "public"),
        "author": post.get("author_name", "Comunidad Cowsmo"),
        "avatar_url": post.get("author_avatar_url"),
        "country": post["country"],
        "region": post["region"],
        "language": post["language"],
        "created_at": post["created_at"],
        "updated_at": post["updated_at"],
        "category": post["category"],
        "content": post["content"],
        "media_url": post.get("media_url"),
        "likes_count": post.get("likes_count", 0),
        "comments_count": post.get("comments_count", 0),
        "status": post["status"],
        "moderation_censored": post.get("moderation_censored", False),
        "moderation_reason": post.get("moderation_reason"),
        "liked_by_user": liked_by_user,
    }


@router.post("/social/posts", status_code=201)
def create_player_social_post(data: SocialPostCreate, user=Depends(require_roles("user"))):
    society_points = ensure_reputation_initialized(user["_id"])
    profile = db.profiles.find_one(
        {"user_id": user["_id"]},
        {"_id": 0, "display_name": 1, "avatar_url": 1, "society_points": 1},
    )
    censored_content, moderation_reason = censor_text(data.content)
    censored_category, category_reason = censor_text(data.category)
    if category_reason and moderation_reason is None:
        moderation_reason = category_reason

    now = datetime.now(timezone.utc)
    media_url = data.media_base64 or data.media_url
    post = {
        "_id": str(uuid4()),
        "zone": data.zone,
        "privacy": data.privacy,
        "country": data.country,
        "region": data.region,
        "language": data.language,
        "category": censored_category,
        "content": censored_content,
        "media_url": media_url,
        "status": "published" if data.status != "hidden" else "hidden",
        "author_id": user["_id"],
        "author_name": profile.get("display_name", "Jugador Cowsmo") if profile else "Jugador Cowsmo",
        "author_avatar_url": profile.get("avatar_url") if profile else None,
        "likes_count": 0,
        "comments_count": 0,
        "moderation_censored": moderation_reason is not None,
        "moderation_reason": moderation_reason,
        "created_at": now,
        "updated_at": now,
    }
    db.social_posts.insert_one(post)
    record_user_activity(
        user["_id"],
        "social_post_created",
        "Publicaste en Social",
        f"Creaste una publicación en la Zona {'Verde' if post['zone'] == 'green' else 'Azul'}.",
        reference_type="post",
        reference_id=post["_id"],
    )

    if moderation_reason:
        society_points = penalize_reputation(
            user["_id"],
            reason=f"Publicación censurada por el filtro de convivencia: {moderation_reason}",
            reference_type="post",
            reference_id=post["_id"],
            event_key=f"moderation:post:{post['_id']}",
        )

    result = serialize_social_post(post)
    result["society_points"] = society_points
    result["moderation_message"] = (
        "Tu publicación fue publicada con contenido censurado. Se restaron 5 Puntos de confianza."
        if moderation_reason else "Tu publicación fue publicada correctamente."
    )
    return result


@router.patch("/social/posts/{post_id}")
def update_player_social_post(
    post_id: str,
    data: SocialPostUpdate,
    user=Depends(get_current_user),
):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(400, "No hay cambios para guardar")
    if any(value is None for key, value in changes.items() if key not in {"media_url", "media_base64"}):
        raise HTTPException(422, "Los campos enviados no pueden estar vacíos")
    post = db.social_posts.find_one({"_id": post_id, "author_id": user["_id"]})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    if "media_base64" in changes:
        changes["media_url"] = changes.pop("media_base64")

    moderation_reason = post.get("moderation_reason")
    for field in ("category", "content"):
        if field in changes:
            censored_value, reason = censor_text(changes[field])
            changes[field] = censored_value
            if reason:
                changes["moderation_censored"] = True
                changes["moderation_reason"] = reason
                moderation_reason = reason
    if changes.get("status", post.get("status", "published")) == "published":
        for field in ("category", "content"):
            base_value = changes.get(field, post.get(field, ""))
            censored_value, reason = censor_text(base_value)
            if reason:
                changes[field] = censored_value
                changes["moderation_censored"] = True
                changes["moderation_reason"] = reason
                moderation_reason = reason

    changes["updated_at"] = datetime.now(timezone.utc)
    result = db.social_posts.update_one(
        {"_id": post_id, "author_id": user["_id"]},
        {"$set": changes},
    )
    if not result.matched_count:
        raise HTTPException(404, "Publicación no encontrada")
    record_user_activity(
        user["_id"],
        "social_post_updated",
        "Editaste una publicación",
        "Actualizaste una publicación de Social.",
        reference_type="post",
        reference_id=post_id,
    )

    society_points = None
    if moderation_reason and not post.get("moderation_censored"):
        society_points = penalize_reputation(
            user["_id"],
            reason=f"Publicación censurada por el filtro de convivencia: {moderation_reason}",
            reference_type="post",
            reference_id=post_id,
            event_key=f"moderation:post:{post_id}",
        )

    post = db.social_posts.find_one({"_id": post_id, "author_id": user["_id"]})
    response = serialize_social_post(post)
    response["moderation_message"] = (
        "Publicación actualizada con contenido censurado."
        if moderation_reason else "Publicación actualizada correctamente."
    )
    if society_points is not None:
        response["society_points"] = society_points
    return response


@router.get("/social/posts")
def list_social_posts(
    zone: Literal["green", "blue"] | None = None,
    country: str | None = Query(default=None, max_length=80),
    region: str | None = Query(default=None, max_length=100),
    language: Literal["Español", "English"] | None = None,
    limit: int = Query(default=100, ge=1, le=200),
    user=Depends(get_current_user),
):
    query = {"status": "published", **visible_social_posts(user["_id"])}
    if zone:
        query["zone"] = zone
    if country:
        query["country"] = country
    if language:
        query["language"] = language
    hidden_items = list(db.hidden_social_items.find({"user_id": user["_id"]}, {"_id": 0, "target_type": 1, "target_id": 1}))
    hidden_post_ids = [item["target_id"] for item in hidden_items if item["target_type"] == "post"]
    hidden_author_ids = [item["target_id"] for item in hidden_items if item["target_type"] == "author"]
    query["_id"] = {"$nin": hidden_post_ids}
    query["author_id"] = {"$nin": hidden_author_ids}
    if region:
        posts = list(db.social_posts.aggregate([
            {"$match": query},
            {"$addFields": {
                "_region_priority": {
                    "$cond": [{"$eq": ["$region", region]}, 0, 1],
                },
            }},
            {"$sort": {"_region_priority": 1, "created_at": -1}},
            {"$limit": limit},
            {"$project": {"_region_priority": 0}},
        ]))
    else:
        posts = list(db.social_posts.find(query).sort("created_at", -1).limit(limit))
    post_ids = [post["_id"] for post in posts]
    liked_ids = {
        item["post_id"]
        for item in db.social_likes.find({"user_id": user["_id"], "post_id": {"$in": post_ids}}, {"_id": 0, "post_id": 1})
    }
    items = [serialize_social_post(post, post["_id"] in liked_ids) for post in posts]
    return {"items": items, "total": len(items)}


def serialize_social_comment(comment):
    return {
        "id": comment["_id"],
        "post_id": comment["post_id"],
        "parent_comment_id": comment.get("parent_comment_id"),
        "author_id": comment["author_id"],
        "author": comment["author_name"],
        "avatar_url": comment.get("author_avatar_url"),
        "text": comment["text"],
        "created_at": comment["created_at"],
        "moderation_censored": comment.get("moderation_censored", False),
    }


@router.get("/social/posts/{post_id}/comments")
def list_social_comments(
    post_id: str,
    limit: int = Query(default=200, ge=1, le=500),
    user=Depends(get_current_user),
):
    if not db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])}, {"_id": 1}):
        raise HTTPException(404, "Publicación no encontrada")
    comments = list(
        db.social_comments.find({"post_id": post_id, "status": "published"})
        .sort("created_at", 1)
        .limit(limit)
    )
    total = db.social_comments.count_documents({"post_id": post_id, "status": "published"})
    return {"items": [serialize_social_comment(comment) for comment in comments], "total": total}


@router.post("/social/posts/{post_id}/comments", status_code=201)
def create_social_comment(
    post_id: str,
    data: SocialCommentCreate,
    user=Depends(get_current_user),
):
    post = db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    if data.parent_comment_id and not db.social_comments.find_one({
        "_id": data.parent_comment_id,
        "post_id": post_id,
        "status": "published",
    }):
        raise HTTPException(404, "Comentario al que intentas responder no encontrado")

    profile = db.profiles.find_one(
        {"user_id": user["_id"]},
        {"_id": 0, "display_name": 1, "avatar_url": 1},
    )
    censored_text, moderation_reason = censor_text(data.text)
    now = datetime.now(timezone.utc)
    comment = {
        "_id": str(uuid4()),
        "post_id": post_id,
        "parent_comment_id": data.parent_comment_id,
        "author_id": user["_id"],
        "author_name": profile.get("display_name", "Jugador Cowsmo") if profile else "Jugador Cowsmo",
        "author_avatar_url": profile.get("avatar_url") if profile else None,
        "text": censored_text,
        "moderation_censored": moderation_reason is not None,
        "moderation_reason": moderation_reason,
        "status": "published",
        "created_at": now,
        "updated_at": now,
    }
    db.social_comments.insert_one(comment)
    post_update = db.social_posts.update_one(
        {"_id": post_id, "status": "published", **visible_social_posts(user["_id"])},
        {"$inc": {"comments_count": 1}},
    )
    if not post_update.matched_count:
        db.social_comments.delete_one({"_id": comment["_id"]})
        raise HTTPException(404, "Publicación no encontrada")
    event = {"type": "social.comments.changed", "post_id": post_id}
    if post.get("privacy", "public") == "private":
        connection_manager.publish_personal(post["author_id"], event)
    else:
        connection_manager.publish_broadcast(event)
    society_points = ensure_reputation_initialized(user["_id"])
    if moderation_reason:
        society_points = penalize_reputation(
            user["_id"],
            reason=f"Comentario censurado por el filtro de convivencia: {moderation_reason}",
            reference_type="comment",
            reference_id=comment["_id"],
            event_key=f"moderation:comment:{comment['_id']}",
        )
    post_author_id = post.get("author_id")
    if post_author_id and post_author_id != user["_id"]:
        create_notification(
            post_author_id,
            "Nuevo comentario en tu publicación",
            f"{comment['author_name']} comentó en una de tus publicaciones.",
            notification_type="social_comment",
            reference_type="post",
            reference_id=post_id,
            metadata={"comment_id": comment["_id"]},
            interaction=True,
        )
    result = serialize_social_comment(comment)
    result["society_points"] = society_points
    result["moderation_message"] = (
        "Tu comentario se publicó con contenido censurado. Se restaron 5 Puntos de confianza."
        if moderation_reason else "Comentario publicado."
    )
    return result


@router.get("/favorites")
def list_favorites(user=Depends(get_current_user)):
    items = [{"id": item.pop("_id"), **item} for item in db.favorites.find({"user_id": user["_id"]}).sort("created_at", -1)]
    return {"items": items, "total": len(items)}

@router.post("/favorites", status_code=201)
def add_favorite(data: FavoriteCreate, user=Depends(get_current_user)):
    if data.target_type == "article":
        exists = db.wiki_articles.find_one({"_id": data.target_id, "status": "published"})
    elif data.target_type == "post":
        exists = db.social_posts.find_one({"_id": data.target_id, "status": "published", **visible_social_posts(user["_id"])})
    else:
        table = "characters" if data.target_type == "character" else "planets"
        with engine.connect() as connection:
            exists = connection.execute(
                text(f"SELECT id FROM {table} WHERE id=:id AND status='active'"),
                {"id": data.target_id}
            ).first()
    if not exists:
        raise HTTPException(404, "Elemento no encontrado o no disponible")
    document = {"_id": str(uuid4()), "user_id": user["_id"], "target_type": data.target_type, "target_id": data.target_id, "created_at": datetime.now(timezone.utc)}
    try:
        db.favorites.insert_one(document)
    except DuplicateKeyError:
        raise HTTPException(409, "El elemento ya está en favoritos")
    return {"message": "Agregado a favoritos", "id": document["_id"]}

@router.delete("/favorites/{favorite_id}")
def delete_favorite(favorite_id: str, user=Depends(get_current_user)):
    result = db.favorites.delete_one({"_id": favorite_id, "user_id": user["_id"]})
    if not result.deleted_count:
        raise HTTPException(404, "Favorito no encontrado")
    return {"message": "Favorito eliminado"}


@router.post("/social/posts/{post_id}/like")
def like_social_post(post_id: str, user=Depends(get_current_user)):
    post = db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    try:
        db.social_likes.insert_one({
            "_id": str(uuid4()), "user_id": user["_id"], "post_id": post_id,
            "created_at": datetime.now(timezone.utc),
        })
    except DuplicateKeyError:
        return {"liked": True, "likes_count": post.get("likes_count", 0)}
    updated_post = db.social_posts.find_one_and_update(
        {"_id": post_id, "status": "published", **visible_social_posts(user["_id"])},
        {"$inc": {"likes_count": 1}},
        return_document=ReturnDocument.AFTER,
    )
    if not updated_post:
        db.social_likes.delete_one({"user_id": user["_id"], "post_id": post_id})
        raise HTTPException(404, "Publicación no encontrada")
    post_author_id = updated_post.get("author_id")
    if post_author_id and post_author_id != user["_id"]:
        actor_profile = db.profiles.find_one(
            {"user_id": user["_id"]},
            {"_id": 0, "display_name": 1},
        )
        actor_name = actor_profile.get("display_name", "Un usuario") if actor_profile else "Un usuario"
        create_notification(
            post_author_id,
            "A alguien le gustó tu publicación",
            f"A {actor_name} le gustó una de tus publicaciones.",
            notification_type="social_like",
            reference_type="post",
            reference_id=post_id,
            interaction=True,
        )
    if updated_post.get("likes_count", 0) >= 500 and updated_post.get("author_id"):
        claim = db.social_posts.update_one(
            {"_id": post_id, "reputation_rewarded": {"$ne": True}},
            {"$set": {"reputation_rewarded": True, "reputation_rewarded_at": datetime.now(timezone.utc)}},
        )
        if claim.modified_count:
            author = db.users.find_one({"_id": updated_post["author_id"]})
            if author and author.get("role") == "user":
                reward_reputation_point(
                    updated_post["author_id"],
                    reason="La publicación alcanzó 500 Me gusta",
                    reference_type="post",
                    reference_id=post_id,
                    event_key=f"reward:post:{post_id}:500-likes",
                )
    return {"liked": True, "likes_count": updated_post.get("likes_count", 0)}


@router.delete("/social/posts/{post_id}/like")
def unlike_social_post(post_id: str, user=Depends(get_current_user)):
    post = db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    result = db.social_likes.delete_one({"user_id": user["_id"], "post_id": post_id})
    if result.deleted_count:
        db.social_posts.update_one({"_id": post_id, "likes_count": {"$gt": 0}}, {"$inc": {"likes_count": -1}})
    post = db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    return {"liked": False, "likes_count": post.get("likes_count", 0)}


@router.post("/social/posts/{post_id}/hide")
def hide_social_content(post_id: str, data: SocialHideCreate, user=Depends(get_current_user)):
    post = db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    target_type = data.scope
    target_id = post_id if target_type == "post" else post.get("author_id")
    if not target_id:
        raise HTTPException(409, "No se pudo identificar al autor de la publicación")
    try:
        db.hidden_social_items.insert_one({
            "_id": str(uuid4()), "user_id": user["_id"], "target_type": target_type,
            "target_id": target_id, "created_at": datetime.now(timezone.utc),
        })
    except DuplicateKeyError:
        pass
    return {"message": "Contenido oculto para tu cuenta"}


@router.post("/social/posts/{post_id}/report", status_code=201)
def report_social_content(post_id: str, data: SocialReportCreate, user=Depends(get_current_user)):
    post = db.social_posts.find_one({"_id": post_id, "status": "published", **visible_social_posts(user["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    if data.target == "profile" and not post.get("author_id"):
        raise HTTPException(409, "No se pudo identificar al autor de la publicación")
    target_id = post_id if data.target == "post" else post["author_id"]
    reported_user_id = post.get("author_id")
    report = {
        "_id": str(uuid4()), "reporter_id": user["_id"], "target_type": data.target,
        "target_id": target_id, "post_id": post_id, "reported_user_id": reported_user_id,
        "reason": data.reason,
        "status": "pending", "created_at": datetime.now(timezone.utc),
    }
    try:
        db.social_reports.insert_one(report)
    except DuplicateKeyError:
        raise HTTPException(409, "Ya enviaste un reporte sobre este contenido")
    target_description = "una publicación" if data.target == "post" else "un perfil"
    record_user_activity(
        user["_id"],
        "social_report_submitted",
        "Enviaste un reporte",
        f"Reportaste {target_description}. Estado: pendiente.",
        reference_type="report",
        reference_id=report["_id"],
        metadata={"status": "pending", "target_type": data.target},
    )
    if reported_user_id and reported_user_id != user["_id"]:
        create_notification(
            reported_user_id,
            "Tu contenido recibió un reporte",
            "Se recibió un reporte sobre una publicación o perfil asociado a tu cuenta. El equipo lo revisará.",
            notification_type="report_received",
            reference_type="report",
            reference_id=report["_id"],
            metadata={"target_type": data.target},
        )
    return {"message": "Reporte enviado para revisión"}

@router.get("/notifications")
def list_notifications(unread_only: bool = False, user=Depends(get_current_user)):
    query = {"user_id": user["_id"]}
    if unread_only:
        query["read"] = False
    items = [{"id": item.pop("_id"), **item} for item in db.notifications.find(query).sort("created_at", -1).limit(100)]
    return {"items": items, "total": len(items)}

@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(notification_id: str, user=Depends(get_current_user)):
    result = db.notifications.update_one({"_id": notification_id, "user_id": user["_id"]}, {"$set": {"read": True, "read_at": datetime.now(timezone.utc)}})
    if not result.matched_count:
        raise HTTPException(404, "Notificación no encontrada")
    return {"message": "Notificación marcada como leída"}

@router.get("/activity")
def list_activity(limit: int = Query(default=50, ge=1, le=100), user=Depends(get_current_user)):
    items = list(db.activity_history.find({"user_id": user["_id"]}, {"_id": 0}).sort("created_at", -1).limit(limit))
    return {"items": items, "total": len(items)}


@router.get("/activity-center")
def list_activity_center(
    limit: int = Query(default=100, ge=1, le=200),
    user=Depends(get_current_user),
):
    user_id = user["_id"]
    notifications = list(
        db.notifications.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    )
    activities = list(
        db.activity_history.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    )
    reports = list(
        db.social_reports.find({"reporter_id": user_id}).sort("created_at", -1).limit(limit)
    )
    items = [
        {
            "id": notification["_id"],
            "kind": "notification",
            "title": notification.get("title", "Notificación de Cowsmo"),
            "description": notification.get("message", ""),
            "type": notification.get("type", "system"),
            "read": notification.get("read", False),
            "created_at": notification["created_at"],
            "reference_type": notification.get("reference_type"),
            "reference_id": notification.get("reference_id"),
            "metadata": notification.get("metadata", {}),
        }
        for notification in notifications
    ]
    items.extend(
        {
            **{key: value for key, value in activity.items() if key != "_id"},
            "id": activity["_id"],
            "kind": "activity",
        }
        for activity in activities
    )
    items.extend(
        {
            "id": report["_id"],
            "kind": "report",
            "title": "Reporte enviado",
            "description": report.get("reason", ""),
            "status": report.get("status", "pending"),
            "target_type": report.get("target_type"),
            "target_id": report.get("target_id"),
            "created_at": report["created_at"],
            "reference_type": "report",
            "reference_id": report["_id"],
        }
        for report in reports
    )
    items.sort(key=lambda item: item["created_at"], reverse=True)
    return {"items": items[:limit], "total": len(items)}


@router.get("/achievements")
def list_achievements(user=Depends(get_current_user)):
    unlocked = list(db.user_achievements.find({"user_id": user["_id"]}, {"_id": 0}))
    for achievement in unlocked:
        achievement.setdefault("award_source", "legacy_unverified")
    return {"items": unlocked, "total": len(unlocked)}
