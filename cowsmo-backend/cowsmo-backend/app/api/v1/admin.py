from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Literal
from pymongo import ReturnDocument
from app.database.mongodb import db
from app.core.dependencies import require_roles
from app.core.websocket_manager import connection_manager
from app.core.social_visibility import visible_social_posts
from app.schemas import (
    WikiCreate, RoleUpdate, StatusUpdate, SeasonCreate, SocialPostCreate,
    SocialPostUpdate, SocialReportResolution, SystemAnnouncement,
)
from app.database.mysql import engine
from sqlalchemy import text
from app.api.v1.social import serialize_social_post
from app.core.content_moderation import censor_text
from app.core.social_reputation import adjust_reputation, penalize_reputation
from app.core.user_events import create_notification, record_user_activity


router = APIRouter(prefix="/admin", tags=["Administración"])


@router.get("/users")
def list_users(admin=Depends(require_roles("admin"))):
    users = list(db.users.find({}, {"password_hash": 0}).sort("created_at", -1).limit(500))
    return [{
        "id": item["_id"],
        "email": item["email"],
        "role": item["role"],
        "status": item["status"],
        "created_at": item["created_at"],
    } for item in users]


@router.get("/social/conduct-log")
def list_social_conduct_log(
    direction: Literal["increase", "decrease"] | None = None,
    user_id: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    admin=Depends(require_roles("admin")),
):
    query = {}
    if user_id:
        query["user_id"] = user_id
    if direction == "increase":
        query["change"] = {"$gt": 0}
    elif direction == "decrease":
        query["change"] = {"$lt": 0}
    total = db.social_reputation_logs.count_documents(query)
    entries = list(
        db.social_reputation_logs.find(query)
        .sort("created_at", -1)
        .skip(offset)
        .limit(limit)
    )
    user_ids = list({entry["user_id"] for entry in entries})
    profiles = {
        profile["user_id"]: profile
        for profile in db.profiles.find(
            {"user_id": {"$in": user_ids}},
            {"_id": 0, "user_id": 1, "username": 1, "display_name": 1},
        )
    }
    return {
        "items": [
            {
                **{key: value for key, value in entry.items() if key != "_id"},
                "id": entry["_id"],
                "username": profiles.get(entry["user_id"], {}).get("username", "usuario"),
                "display_name": profiles.get(entry["user_id"], {}).get("display_name", "Usuario"),
            }
            for entry in entries
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.patch("/users/{user_id}/role")
def update_user_role(user_id: str, data: RoleUpdate, admin=Depends(require_roles("admin"))):
    if user_id == admin["_id"] and data.role != "admin":
        raise HTTPException(400, "No puedes quitarte tu propio rol de administrador")
    result = db.users.update_one({"_id": user_id}, {"$set": {"role": data.role, "updated_at": datetime.now(timezone.utc)}})
    if not result.matched_count:
        raise HTTPException(404, "Usuario no encontrado")
    connection_manager.disconnect_user(user_id)
    return {"message": "Rol actualizado"}


@router.patch("/users/{user_id}/status")
def update_user_status(user_id: str, data: StatusUpdate, admin=Depends(require_roles("admin"))):
    if user_id == admin["_id"] and data.status != "active":
        raise HTTPException(400, "No puedes desactivar tu propia cuenta desde esta operación")
    result = db.users.update_one({"_id": user_id}, {"$set": {"status": data.status, "updated_at": datetime.now(timezone.utc)}})
    if not result.matched_count:
        raise HTTPException(404, "Usuario no encontrado")
    if data.status != "active":
        db.refresh_sessions.update_many(
            {"user_id": user_id, "revoked_at": None},
            {"$set": {"revoked_at": datetime.now(timezone.utc)}}
        )
        connection_manager.disconnect_user(user_id)
    return {"message": "Estado actualizado"}


@router.post("/wiki/articles", status_code=201)
def create_article(data: WikiCreate, admin=Depends(require_roles("admin"))):
    if db.wiki_articles.find_one({"slug": data.slug}):
        raise HTTPException(409, "El slug ya existe")
    now = datetime.now(timezone.utc)
    article_id = str(uuid4())
    db.wiki_articles.insert_one({
        "_id": article_id,
        **data.model_dump(),
        "author_id": admin["_id"],
        "created_at": now,
        "updated_at": now,
    })
    return {"message": "Artículo creado", "article_id": article_id}


@router.patch("/scores/{score_id}/validate")
def validate_score(score_id: str, admin=Depends(require_roles("admin"))):
    score = db.game_scores.find_one({"_id": score_id})
    if not score:
        raise HTTPException(404, "Puntuación pendiente no encontrada")
    if score.get("validation_status") == "pending":
        result = db.game_scores.update_one(
            {"_id": score_id, "validation_status": "pending"},
            {"$set": {"validation_status": "validated", "validated_at": datetime.now(timezone.utc), "validated_by": admin["_id"]}}
        )
        if not result.matched_count:
            score = db.game_scores.find_one({"_id": score_id})
            if not score or score.get("validation_status") != "validated":
                raise HTTPException(409, "La puntuación ya no está pendiente")
    elif score.get("validation_status") != "validated":
        raise HTTPException(409, "La puntuación no está pendiente de validación")
    return {"message": "Puntuación validada"}


@router.post("/seasons", status_code=201)
def create_season(data: SeasonCreate, admin=Depends(require_roles("admin"))):
    try:
        start = datetime.fromisoformat(data.start_date)
        end = datetime.fromisoformat(data.end_date)
    except ValueError:
        raise HTTPException(400, "Fechas ISO 8601 inválidas")
    if end <= start:
        raise HTTPException(400, "La fecha final debe ser posterior a la inicial")
    season_id = str(uuid4())
    with engine.begin() as connection:
        if data.status == "active":
            connection.execute(text("UPDATE seasons SET status='closed' WHERE status='active'"))
        connection.execute(text("""INSERT INTO seasons (id, name, description, start_date, end_date, status)
            VALUES (:id, :name, :description, :start_date, :end_date, :status)"""), {
            "id": season_id, "name": data.name, "description": data.description,
            "start_date": start, "end_date": end, "status": data.status
        })
    return {"message": "Temporada creada", "season_id": season_id}


@router.get("/scores/pending")
def list_pending_scores(admin=Depends(require_roles("admin"))):
    scores = list(db.game_scores.find({"validation_status": "pending"}).sort("played_at", -1).limit(500))
    output = []
    for score in scores:
        profile = db.profiles.find_one({"user_id": score["user_id"]}, {"_id": 0, "username": 1, "display_name": 1})
        output.append({
            "id": score["_id"], "user_id": score["user_id"],
            "username": profile.get("username") if profile else None,
            "display_name": profile.get("display_name") if profile else None,
            "world_id": score["world_id"], "level_id": score["level_id"],
            "score": score["score"], "duration_seconds": score["duration_seconds"],
            "platform": score["platform"], "played_at": score["played_at"],
            "submission_source": score.get("submission_source", "client_declared"),
        })
    return {"items": output, "total": len(output)}


@router.get("/social/posts")
def list_social_posts(
    status: Literal["draft", "published", "hidden"] | None = None,
    limit: int = Query(default=100, ge=1, le=200),
    admin=Depends(require_roles("admin")),
):
    query = {**visible_social_posts(admin["_id"])}
    if status:
        query["status"] = status
    posts = list(db.social_posts.find(query).sort("created_at", -1).limit(limit))
    items = [serialize_social_post(post) for post in posts]
    return {"items": items, "total": len(items)}


@router.post("/social/posts", status_code=201)
def create_social_post(data: SocialPostCreate, admin=Depends(require_roles("admin"))):
    profile = db.profiles.find_one(
        {"user_id": admin["_id"]},
        {"_id": 0, "display_name": 1, "avatar_url": 1},
    )
    now = datetime.now(timezone.utc)
    censored_content, content_reason = censor_text(data.content)
    censored_category, category_reason = censor_text(data.category)
    moderation_reason = content_reason or category_reason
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
        "status": data.status,
        "author_id": admin["_id"],
        "author_name": profile.get("display_name", "Equipo Cowsmo") if profile else "Equipo Cowsmo",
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
        admin["_id"],
        "social_post_created",
        "Creaste una publicación",
        f"Creaste una publicación en estado {post['status']}.",
        reference_type="post",
        reference_id=post["_id"],
    )
    return serialize_social_post(post)


@router.patch("/social/posts/{post_id}")
def update_social_post(post_id: str, data: SocialPostUpdate, admin=Depends(require_roles("admin"))):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(400, "No hay cambios para guardar")
    if any(value is None for key, value in changes.items() if key != "media_url"):
        raise HTTPException(422, "Los campos enviados no pueden estar vacíos")
    post = db.social_posts.find_one({"_id": post_id, **visible_social_posts(admin["_id"])})
    if not post:
        raise HTTPException(404, "Publicación no encontrada")
    if "privacy" in changes and post.get("author_id") != admin["_id"] and changes["privacy"] != post.get("privacy", "public"):
        raise HTTPException(403, "Solo el autor puede cambiar la privacidad")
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
    if changes.get("status", post["status"]) == "published":
        for field in ("category", "content"):
            base_value = changes.get(field, post.get(field, ""))
            censored_value, reason = censor_text(base_value)
            if reason:
                changes[field] = censored_value
                changes["moderation_censored"] = True
                changes["moderation_reason"] = reason
                moderation_reason = reason
    changes["updated_at"] = datetime.now(timezone.utc)
    result = db.social_posts.update_one({"_id": post_id, **visible_social_posts(admin["_id"])}, {"$set": changes})
    if not result.matched_count:
        raise HTTPException(404, "Publicación no encontrada")
    if moderation_reason and not post.get("moderation_censored"):
        author_id = post.get("author_id")
        author = db.users.find_one({"_id": author_id}) if author_id else None
        if author and author.get("role") == "user":
            penalize_reputation(
                author_id,
                reason=f"Publicación censurada por el filtro de convivencia: {moderation_reason}",
                reference_type="post",
                reference_id=post_id,
                event_key=f"moderation:post:{post_id}",
            )
    post = db.social_posts.find_one({"_id": post_id, **visible_social_posts(admin["_id"])})
    record_user_activity(
        admin["_id"],
        "social_post_updated",
        "Editaste una publicación",
        "Actualizaste una publicación de Social.",
        reference_type="post",
        reference_id=post_id,
    )
    return serialize_social_post(post)


@router.delete("/social/posts/{post_id}")
def delete_social_post(post_id: str, admin=Depends(require_roles("admin"))):
    result = db.social_posts.delete_one({"_id": post_id, **visible_social_posts(admin["_id"])})
    if not result.deleted_count:
        raise HTTPException(404, "Publicación no encontrada")
    return {"message": "Publicación eliminada"}


@router.get("/social/reports")
def list_social_reports(
    status: Literal["pending", "reviewing", "approved", "rejected"] | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=200),
    admin=Depends(require_roles("admin")),
):
    query = {"status": status} if status else {}
    reports = list(db.social_reports.find(query).sort("created_at", -1).limit(limit))
    post_ids = [
        report["post_id"] for report in reports
        if report.get("post_id")
    ]
    posts = {
        post["_id"]: post
        for post in db.social_posts.find(
            {"_id": {"$in": post_ids}, **visible_social_posts(admin["_id"])},
            {"_id": 1, "author_id": 1, "category": 1},
        )
    }
    reported_user_ids = {
        report.get("reported_user_id")
        or (report.get("target_id") if report.get("target_type") == "profile" else posts.get(report.get("post_id"), {}).get("author_id"))
        for report in reports
    }
    user_ids = {
        report["reporter_id"] for report in reports if report.get("reporter_id")
    } | {user_id for user_id in reported_user_ids if user_id}
    profiles = {
        profile["user_id"]: profile
        for profile in db.profiles.find(
            {"user_id": {"$in": list(user_ids)}},
            {"_id": 0, "user_id": 1, "username": 1, "display_name": 1},
        )
    }
    items = []
    for report in reports:
        post = posts.get(report.get("post_id"), {})
        reported_user_id = (
            report.get("reported_user_id")
            or (report.get("target_id") if report.get("target_type") == "profile" else post.get("author_id"))
        )
        reporter = profiles.get(report.get("reporter_id"), {})
        reported = profiles.get(reported_user_id, {})
        items.append({
            "id": report["_id"],
            "reporter_id": report.get("reporter_id"),
            "reporter_name": reporter.get("display_name", "Usuario"),
            "reporter_username": reporter.get("username", "usuario"),
            "reported_user_id": reported_user_id,
            "reported_name": reported.get("display_name", "Usuario no disponible"),
            "reported_username": reported.get("username", "usuario"),
            "target_type": report.get("target_type"),
            "target_id": report.get("target_id"),
            "post_id": report.get("post_id"),
            "post_category": post.get("category", ""),
            "reason": report.get("reason", ""),
            "status": report.get("status", "pending"),
            "created_at": report.get("created_at"),
            "reviewed_at": report.get("reviewed_at"),
            "resolution_note": report.get("resolution_note", ""),
            "reported_user_points_change": report.get("reported_user_points_change", 0),
            "reporter_points_change": report.get("reporter_points_change", 0),
            "can_resolve": (
                report.get("status", "pending") == "pending"
                or report.get("reviewed_by") == admin["_id"]
            ),
            "resolution": report.get("resolution", {}),
        })
    return {"items": items, "total": db.social_reports.count_documents(query)}


@router.patch("/social/reports/{report_id}/resolve")
def resolve_social_report(
    report_id: str,
    data: SocialReportResolution,
    admin=Depends(require_roles("admin")),
):
    report = db.social_reports.find_one({"_id": report_id})
    if not report:
        raise HTTPException(404, "Reporte no encontrado")
    reported_user_id = report.get("reported_user_id")
    if not reported_user_id:
        if report.get("target_type") == "profile":
            reported_user_id = report.get("target_id")
        else:
            post = db.social_posts.find_one({"_id": report.get("post_id")}, {"_id": 0, "author_id": 1})
            reported_user_id = post.get("author_id") if post else None
    if not reported_user_id:
        raise HTTPException(409, "No se pudo identificar al usuario reportado")
    if data.reported_user_points_change and not db.profiles.find_one({"user_id": reported_user_id}, {"_id": 1}):
        raise HTTPException(409, "No existe el perfil del usuario reportado")
    if data.reporter_points_change and not db.profiles.find_one({"user_id": report["reporter_id"]}, {"_id": 1}):
        raise HTTPException(409, "No existe el perfil del reportante")

    resolution = data.model_dump()
    if report.get("status") == "pending":
        report = db.social_reports.find_one_and_update(
            {"_id": report_id, "status": "pending"},
            {"$set": {
                "status": "reviewing",
                "reviewed_by": admin["_id"],
                "review_started_at": datetime.now(timezone.utc),
                "resolution": resolution,
                "reported_user_id": reported_user_id,
            }},
            return_document=ReturnDocument.AFTER,
        )
        if not report:
            raise HTTPException(409, "El reporte ya está siendo revisado")
    elif report.get("status") == "reviewing" and report.get("reviewed_by") == admin["_id"]:
        resolution = report.get("resolution", resolution)
    else:
        raise HTTPException(409, "El reporte ya fue resuelto")

    resolution_status = resolution["status"]
    status_label = "aprobado" if resolution_status == "approved" else "no aprobado"
    resolution_note = resolution.get("resolution_note", "")
    reason_suffix = f" Nota: {resolution_note}" if resolution_note else ""
    if resolution.get("reported_user_points_change"):
        adjust_reputation(
            reported_user_id,
            resolution["reported_user_points_change"],
            reason=f"Reporte {status_label}: ajuste manual del administrador.{reason_suffix}",
            reference_type="report",
            reference_id=report_id,
            event_key=f"report:{report_id}:reported-user",
        )
    if resolution.get("reporter_points_change"):
        adjust_reputation(
            report["reporter_id"],
            resolution["reporter_points_change"],
            reason=f"Reporte {status_label}: ajuste manual del administrador.{reason_suffix}",
            reference_type="report",
            reference_id=report_id,
            event_key=f"report:{report_id}:reporter",
        )

    reviewed_at = datetime.now(timezone.utc)
    result = db.social_reports.update_one(
        {"_id": report_id, "status": "reviewing", "reviewed_by": admin["_id"]},
        {"$set": {
            "status": resolution_status,
            "reviewed_at": reviewed_at,
            "resolution_note": resolution_note,
            "reported_user_id": reported_user_id,
            "reported_user_points_change": resolution.get("reported_user_points_change", 0),
            "reporter_points_change": resolution.get("reporter_points_change", 0),
        }},
    )
    if not result.matched_count:
        raise HTTPException(409, "No se pudo finalizar la revisión del reporte")

    report_message = f"Tu reporte fue revisado y quedó {status_label}."
    if resolution_note:
        report_message += f" {resolution_note}"
    create_notification(
        report["reporter_id"],
        "Se revisó tu reporte",
        report_message,
        notification_type="report_status",
        reference_type="report",
        reference_id=report_id,
        metadata={"status": resolution_status},
    )
    record_user_activity(
        report["reporter_id"],
        "social_report_resolved",
        "Se revisó tu reporte",
        report_message,
        reference_type="report",
        reference_id=report_id,
        metadata={"status": resolution_status},
    )
    if reported_user_id != report["reporter_id"]:
        create_notification(
            reported_user_id,
            "Se revisó un reporte sobre tu contenido",
            f"El reporte quedó {status_label}.",
            notification_type="report_status",
            reference_type="report",
            reference_id=report_id,
            metadata={"status": resolution_status},
        )
    record_user_activity(
        admin["_id"],
        "social_report_resolved",
        "Resolviste un reporte",
        f"Marcaste un reporte como {status_label}.",
        reference_type="report",
        reference_id=report_id,
        metadata={"status": resolution_status},
    )
    return {"id": report_id, "status": resolution_status}


@router.post("/notifications")
def create_system_announcement(
    data: SystemAnnouncement,
    admin=Depends(require_roles("admin")),
):
    announcement_id = str(uuid4())
    users = list(db.users.find(
        {"$or": [{"status": "active"}, {"status": {"$exists": False}}]},
        {"_id": 1},
    ))
    for user in users:
        create_notification(
            user["_id"],
            data.title,
            data.message,
            notification_type="system",
            reference_type="announcement",
            reference_id=announcement_id,
            respect_preferences=False,
        )
    record_user_activity(
        admin["_id"],
        "system_announcement_created",
        "Publicaste un aviso general",
        data.title,
        reference_type="announcement",
        reference_id=announcement_id,
        metadata={"recipients": len(users)},
    )
    return {"id": announcement_id, "recipients": len(users)}
