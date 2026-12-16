from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError
from sqlalchemy import bindparam, text
from app.database.mongodb import db
from app.database.mysql import engine
from app.core.dependencies import get_current_user
from app.schemas import ProgressUpdate, ScoreSubmission
from app.core.user_events import create_notification

router = APIRouter(prefix="/game", tags=["Videojuego"])

def _record_declared_level_achievements(user_id: str, declared_level_ids: list[str]) -> None:
    """Record level-count claims as client-declared, never as verified game results."""
    completed_count = len(set(declared_level_ids))
    with engine.connect() as connection:
        achievements = connection.execute(text(
            "SELECT id, name, description, condition_type, condition_value "
            "FROM game_achievements WHERE status='active' AND condition_type='levels_completed'"
        )).mappings().all()

    for achievement in achievements:
        condition_type = achievement["condition_type"]
        condition_value = achievement["condition_value"]
        if condition_type == "levels_completed":
            unlocked = completed_count >= condition_value
        else:
            unlocked = False
        if not unlocked:
            continue
        unlocked_at = datetime.now(timezone.utc)
        document = {
            "_id": str(uuid4()),
            "user_id": user_id,
            "achievement_id": achievement["id"],
            "name": achievement["name"],
            "description": achievement.get("description"),
            "unlocked_at": unlocked_at,
            "award_source": "client_declared",
        }
        try:
            result = db.user_achievements.update_one(
                {"user_id": user_id, "achievement_id": achievement["id"]},
                {"$setOnInsert": document},
                upsert=True,
            )
        except DuplicateKeyError:
            continue
        if result.upserted_id:
            create_notification(
                user_id,
                f"Logro registrado: {achievement['name']}",
                "Basado en progreso declarado por el cliente; no verifica una partida.",
                notification_type="achievement",
                reference_type="achievement",
                reference_id=achievement["id"],
                metadata={"achievement_id": achievement["id"], "award_source": "client_declared"},
            )


def _raise_progress_conflict(user_id: str) -> None:
    latest = db.game_progress.find_one(
        {"user_id": user_id, "game_id": "cowsmo_space_rescue"},
        {"version": 1},
    )
    current_version = latest.get("version", 0) if latest else 0
    raise HTTPException(409, {"message": "Conflicto de versión", "current_version": current_version})


def _validate_progress_catalog(data: ProgressUpdate) -> None:
    with engine.connect() as connection:
        if data.current_world_id:
            world = connection.execute(
                text("SELECT id FROM worlds WHERE id=:id AND status='active'"),
                {"id": data.current_world_id},
            ).first()
            if not world:
                raise HTTPException(400, "Mundo actual no válido")

        if data.current_level_id:
            current_level = connection.execute(
                text("SELECT id, world_id FROM levels WHERE id=:id AND status='active'"),
                {"id": data.current_level_id},
            ).mappings().first()
            if not current_level:
                raise HTTPException(400, "Nivel actual no válido")
            if data.current_world_id and current_level["world_id"] != data.current_world_id:
                raise HTTPException(400, "El nivel actual no pertenece al mundo indicado")

        if data.completed_levels:
            query = text("SELECT id FROM levels WHERE id IN :level_ids").bindparams(
                bindparam("level_ids", expanding=True)
            )
            known_ids = {
                row["id"]
                for row in connection.execute(query, {"level_ids": data.completed_levels}).mappings().all()
            }
            if known_ids != set(data.completed_levels):
                raise HTTPException(400, "El progreso contiene niveles desconocidos")


@router.get("/progress")
def get_progress(user=Depends(get_current_user)):
    progress = db.game_progress.find_one(
        {"user_id": user["_id"], "game_id": "cowsmo_space_rescue"},
        {"_id": 0}
    )
    if progress:
        progress.setdefault("progress_source", "client_declared")
        return progress
    return {
        "user_id": user["_id"],
        "game_id": "cowsmo_space_rescue",
        "progress_source": "client_declared",
        "version": 0,
        "completed_levels": [],
        "completed_secret_objectives": [],
    }


@router.put("/progress")
def update_progress(data: ProgressUpdate, user=Depends(get_current_user)):
    _validate_progress_catalog(data)
    current = db.game_progress.find_one({"user_id": user["_id"], "game_id": "cowsmo_space_rescue"})
    current_version = current.get("version", 0) if current else 0
    if data.base_version != current_version:
        raise HTTPException(409, {"message": "Conflicto de versión", "current_version": current_version})

    completed_levels = sorted({
        *(current or {}).get("completed_levels", []),
        *data.completed_levels,
    })
    completed_secret_objectives = sorted({
        *(current or {}).get("completed_secret_objectives", []),
        *data.completed_secret_objectives,
    })
    now = datetime.now(timezone.utc)
    document = {
        "user_id": user["_id"],
        "game_id": "cowsmo_space_rescue",
        "progress_source": "client_declared",
        "current_world_id": data.current_world_id,
        "current_level_id": data.current_level_id,
        "completed_levels": completed_levels,
        "completed_secret_objectives": completed_secret_objectives,
        "total_play_time_seconds": max(
            (current or {}).get("total_play_time_seconds", 0),
            data.total_play_time_seconds,
        ),
        "version": current_version + 1,
        "updated_at": now,
    }
    selector = {"user_id": user["_id"], "game_id": "cowsmo_space_rescue"}
    if current and "version" in current:
        selector["version"] = current_version
    else:
        selector["version"] = {"$exists": False}
    try:
        result = db.game_progress.replace_one(selector, document, upsert=True)
    except DuplicateKeyError:
        _raise_progress_conflict(user["_id"])
    if result.matched_count != 1 and result.upserted_id is None:
        _raise_progress_conflict(user["_id"])
    _record_declared_level_achievements(user["_id"], completed_levels)
    return {"message": "Progreso actualizado", "version": document["version"]}


@router.post("/scores", status_code=201)
def submit_score(data: ScoreSubmission, user=Depends(get_current_user)):
    def existing_attempt_response():
        existing = db.game_scores.find_one({"attempt_id": data.attempt_id})
        if not existing:
            return None
        if existing.get("user_id") != user["_id"]:
            raise HTTPException(409, "Identificador de partida ya utilizado")
        return {
            "message": "Partida ya registrada",
            "score_id": existing["_id"],
            "status": existing.get("validation_status", "pending"),
            "submission_source": existing.get("submission_source", "client_declared"),
        }

    duplicate_response = existing_attempt_response()
    if duplicate_response:
        return duplicate_response

    with engine.connect() as connection:
        level = connection.execute(
            text("SELECT id, world_id FROM levels WHERE id=:id AND status='active'"),
            {"id": data.level_id}
        ).mappings().first()
        if not level or level["world_id"] != data.world_id:
            raise HTTPException(400, "Nivel o mundo no válido")

        season = connection.execute(
            text("SELECT id FROM seasons WHERE status='active' AND NOW() BETWEEN start_date AND end_date LIMIT 1")
        ).mappings().first()
    if not season:
        raise HTTPException(409, "No existe una temporada activa")

    score_id = str(uuid4())
    score_document = {
        "_id": score_id,
        "attempt_id": data.attempt_id,
        "user_id": user["_id"],
        "game_id": "cowsmo_space_rescue",
        "submission_source": "client_declared",
        "world_id": data.world_id,
        "level_id": data.level_id,
        "season_id": season["id"],
        "score": data.score,
        "duration_seconds": data.duration_seconds,
        "platform": data.platform,
        "validation_status": "pending",
        "played_at": datetime.now(timezone.utc),
    }
    try:
        db.game_scores.insert_one(score_document)
    except DuplicateKeyError:
        duplicate_response = existing_attempt_response()
        if duplicate_response:
            return duplicate_response
        raise
    return {"message": "Puntuación recibida y pendiente de validación", "score_id": score_id, "status": "pending"}
