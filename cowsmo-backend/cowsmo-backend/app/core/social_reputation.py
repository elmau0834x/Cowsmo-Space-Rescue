from datetime import datetime, timezone
from uuid import uuid4

from pymongo.errors import DuplicateKeyError

from app.database.mongodb import db
from app.core.user_events import create_notification, record_user_activity

INITIAL_REPUTATION_POINTS = 100
MAX_REPUTATION_POINTS = 120
MIN_REPUTATION_POINTS = 0
MODERATION_PENALTY_POINTS = 5


def _record_reputation_change(
    user_id: str,
    change: int,
    points_after: int,
    reason: str,
    reference_type: str,
    reference_id: str,
) -> None:
    if not change:
        return
    direction = "aumentaron" if change > 0 else "disminuyeron"
    title = f"Tus puntos de confianza {direction}"
    message = f"{change:+d} puntos: {reason}. Saldo actual: {points_after}/120."
    metadata = {"change": change, "points_after": points_after}
    create_notification(
        user_id,
        title,
        message,
        notification_type="reputation",
        reference_type=reference_type,
        reference_id=reference_id,
        metadata=metadata,
    )
    record_user_activity(
        user_id,
        "reputation_changed",
        title,
        message,
        reference_type=reference_type,
        reference_id=reference_id,
        metadata=metadata,
    )


def ensure_reputation_initialized(user_id: str) -> int:
    db.profiles.update_one(
        {"user_id": user_id, "society_points_initialized": {"$ne": True}},
        {
            "$set": {
                "society_points": INITIAL_REPUTATION_POINTS,
                "society_points_initialized": True,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    profile = db.profiles.find_one({"user_id": user_id}, {"_id": 0, "society_points": 1})
    return profile.get("society_points", INITIAL_REPUTATION_POINTS) if profile else INITIAL_REPUTATION_POINTS


def _apply_reputation_change(
    user_id: str,
    requested_change: int,
    *,
    event_type: str,
    reason: str,
    reference_type: str,
    reference_id: str,
    event_key: str,
) -> tuple[int, int]:
    ensure_reputation_initialized(user_id)
    if event_key:
        existing = db.social_reputation_logs.find_one(
            {"event_key": event_key},
            {"_id": 0, "points_after": 1, "change": 1, "status": 1},
        )
        if existing and existing.get("status") == "applied":
            return existing["points_after"], existing.get("change", 0)
        reservation = {
            "_id": str(uuid4()),
            "user_id": user_id,
            "change": 0,
            "requested_change": requested_change,
            "points_before": None,
            "points_after": None,
            "event_type": event_type,
            "reason": reason,
            "reference_type": reference_type,
            "reference_id": reference_id,
            "event_key": event_key,
            "status": "pending",
            "created_at": datetime.now(timezone.utc),
        }
        try:
            db.social_reputation_logs.insert_one(reservation)
        except DuplicateKeyError:
            existing = db.social_reputation_logs.find_one(
                {"event_key": event_key},
                {"_id": 0, "points_after": 1, "change": 1, "status": 1},
            )
            if existing and existing.get("status") == "applied":
                return existing["points_after"], existing["change"]
            profile = db.profiles.find_one({"user_id": user_id}, {"_id": 0, "society_points": 1})
            return (profile or {}).get("society_points", INITIAL_REPUTATION_POINTS), 0

    for _ in range(10):
        profile = db.profiles.find_one({"user_id": user_id}, {"_id": 0, "society_points": 1})
        if not profile:
            raise RuntimeError(f"No se encontró el perfil de convivencia del usuario {user_id}")
        previous_points = profile.get("society_points", INITIAL_REPUTATION_POINTS)
        next_points = min(MAX_REPUTATION_POINTS, max(MIN_REPUTATION_POINTS, previous_points + requested_change))
        actual_change = next_points - previous_points
        result = db.profiles.update_one(
            {"user_id": user_id, "society_points": previous_points},
            {"$set": {"society_points": next_points, "updated_at": datetime.now(timezone.utc)}},
        )
        if result.matched_count:
            if event_key:
                db.social_reputation_logs.update_one(
                    {"event_key": event_key},
                    {"$set": {
                        "change": actual_change,
                        "points_before": previous_points,
                        "points_after": next_points,
                        "status": "applied",
                        "applied_at": datetime.now(timezone.utc),
                    }},
                )
                _record_reputation_change(
                    user_id,
                    actual_change,
                    next_points,
                    reason,
                    reference_type,
                    reference_id,
                )
                return next_points, actual_change
            else:
                db.social_reputation_logs.insert_one({
                    "_id": str(uuid4()),
                    "user_id": user_id,
                    "change": actual_change,
                    "requested_change": requested_change,
                    "points_before": previous_points,
                    "points_after": next_points,
                    "event_type": event_type,
                    "reason": reason,
                    "reference_type": reference_type,
                    "reference_id": reference_id,
                    "status": "applied",
                    "created_at": datetime.now(timezone.utc),
                })
            _record_reputation_change(
                user_id,
                actual_change,
                next_points,
                reason,
                reference_type,
                reference_id,
            )
            return next_points, actual_change
        if event_key:
            existing = db.social_reputation_logs.find_one(
                {"event_key": event_key},
                {"_id": 0, "points_after": 1, "change": 1, "status": 1},
            )
            if existing and existing.get("status") == "applied":
                return existing["points_after"], existing.get("change", 0)

    raise RuntimeError(f"No se pudo actualizar la convivencia del usuario {user_id} por concurrencia")


def penalize_reputation(
    user_id: str,
    *,
    reason: str = "Contenido censurado por el filtro de convivencia",
    reference_type: str = "moderation",
    reference_id: str = "",
    event_key: str = "",
) -> int:
    points, _ = _apply_reputation_change(
        user_id,
        -MODERATION_PENALTY_POINTS,
        event_type="decrease",
        reason=reason,
        reference_type=reference_type,
        reference_id=reference_id,
        event_key=event_key,
    )
    return points


def reward_reputation_point(
    user_id: str,
    *,
    reason: str = "Publicación alcanzó 500 Me gusta",
    reference_type: str = "post",
    reference_id: str = "",
    event_key: str = "",
) -> bool:
    previous = ensure_reputation_initialized(user_id)
    if previous >= MAX_REPUTATION_POINTS:
        return False
    _, actual_change = _apply_reputation_change(
        user_id,
        1,
        event_type="increase",
        reason=reason,
        reference_type=reference_type,
        reference_id=reference_id,
        event_key=event_key,
    )
    return actual_change > 0


def adjust_reputation(
    user_id: str,
    change: int,
    *,
    reason: str,
    reference_type: str,
    reference_id: str,
    event_key: str,
) -> int:
    if change == 0:
        return ensure_reputation_initialized(user_id)
    if abs(change) > MAX_REPUTATION_POINTS:
        raise ValueError(f"El ajuste no puede exceder {MAX_REPUTATION_POINTS} puntos")
    points, _ = _apply_reputation_change(
        user_id,
        change,
        event_type="increase" if change > 0 else "decrease",
        reason=reason,
        reference_type=reference_type,
        reference_id=reference_id,
        event_key=event_key,
    )
    return points
