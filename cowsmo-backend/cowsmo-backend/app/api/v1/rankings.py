from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text
from app.database.mysql import engine
from app.database.mongodb import db

router = APIRouter(prefix="/rankings", tags=["Rankings"])


def _validate_level(level_id: str | None):
    if not level_id:
        return
    with engine.connect() as connection:
        exists = connection.execute(
            text("SELECT id FROM levels WHERE id=:id AND status='active'"),
            {"id": level_id},
        ).first()
    if not exists:
        raise HTTPException(404, "Nivel no encontrado")


def _calculate(season_id: str | None, limit: int, level_id: str | None = None):
    match = {"validation_status": "validated"}
    if season_id:
        match["season_id"] = season_id
    if level_id:
        match["level_id"] = level_id

    pipeline = [
        {"$match": match},
        {"$sort": {"score": -1, "duration_seconds": 1}},
        {"$group": {
            "_id": {"user_id": "$user_id", "level_id": "$level_id"},
            "best_score": {"$first": "$score"},
            "best_time": {"$first": "$duration_seconds"}
        }},
        {"$group": {
            "_id": "$_id.user_id",
            "total_score": {"$sum": "$best_score"},
            "total_time": {"$sum": "$best_time"},
            "levels_count": {"$sum": 1}
        }},
        {"$sort": {"total_score": -1, "total_time": 1, "_id": 1}},
        {"$limit": limit}
    ]
    results = list(db.game_scores.aggregate(pipeline))
    output = []
    for position, result in enumerate(results, start=1):
        profile = db.profiles.find_one(
            {"user_id": result["_id"]},
            {"_id": 0, "username": 1, "display_name": 1, "is_demo": 1},
        )
        output.append({
            "position": position,
            "user_id": result["_id"],
            "username": profile.get("username") if profile else None,
            "display_name": profile.get("display_name") if profile else None,
            "is_demo": profile.get("is_demo", False) if profile else False,
            "total_score": result["total_score"],
            "best_attempts_time_seconds": result["total_time"],
            "levels_count": result["levels_count"],
        })
    return output


@router.get("/global")
def global_ranking(
    limit: int = Query(default=100, ge=1, le=500),
    level_id: str | None = None,
):
    _validate_level(level_id)
    return {"type": "global", "level_id": level_id, "items": _calculate(None, limit, level_id)}


@router.get("/seasons")
def list_seasons():
    with engine.connect() as connection:
        rows = connection.execute(text(
            "SELECT id, name, start_date, end_date, status FROM seasons ORDER BY start_date DESC"
        )).mappings().all()
    return {"items": [dict(row) for row in rows]}


@router.get("/seasons/{season_id}")
def season_ranking(
    season_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    level_id: str | None = None,
):
    with engine.connect() as connection:
        exists = connection.execute(
            text("SELECT id FROM seasons WHERE id=:id"),
            {"id": season_id}
        ).first()
    if not exists:
        raise HTTPException(404, "Temporada no encontrada")
    _validate_level(level_id)
    return {
        "type": "season",
        "season_id": season_id,
        "level_id": level_id,
        "items": _calculate(season_id, limit, level_id),
    }
