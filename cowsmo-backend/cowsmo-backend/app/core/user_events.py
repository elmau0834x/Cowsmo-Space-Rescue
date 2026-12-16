from datetime import datetime, timezone
from uuid import uuid4

from app.core.websocket_manager import connection_manager
from app.database.mongodb import db


def create_notification(
    user_id: str,
    title: str,
    message: str,
    *,
    notification_type: str,
    reference_type: str | None = None,
    reference_id: str | None = None,
    metadata: dict | None = None,
    respect_preferences: bool = True,
    interaction: bool = False,
) -> dict | None:
    if respect_preferences:
        profile = db.profiles.find_one(
            {"user_id": user_id},
            {"_id": 0, "preferences.notifications_enabled": 1, "social_preferences.interaction_notifications": 1},
        )
        preferences = (profile or {}).get("preferences", {})
        social_preferences = (profile or {}).get("social_preferences", {})
        if preferences.get("notifications_enabled") is False:
            return None
        if interaction and social_preferences.get("interaction_notifications") is False:
            return None

    now = datetime.now(timezone.utc)
    notification = {
        "_id": str(uuid4()),
        "user_id": user_id,
        "type": notification_type,
        "title": title,
        "message": message,
        "read": False,
        "reference_type": reference_type,
        "reference_id": reference_id,
        "metadata": metadata or {},
        "created_at": now,
    }
    db.notifications.insert_one(notification)
    connection_manager.publish_personal(user_id, {
        "type": "notification.created",
        "notification": {
            "id": notification["_id"],
            "type": notification_type,
            "title": title,
            "message": message,
            "read": False,
            "reference_type": reference_type,
            "reference_id": reference_id,
            "metadata": metadata or {},
            "created_at": now.isoformat(),
        },
    })
    return notification


def record_user_activity(
    user_id: str,
    action: str,
    title: str,
    description: str,
    *,
    reference_type: str | None = None,
    reference_id: str | None = None,
    metadata: dict | None = None,
) -> dict:
    now = datetime.now(timezone.utc)
    activity = {
        "_id": str(uuid4()),
        "user_id": user_id,
        "action": action,
        "title": title,
        "description": description,
        "reference_type": reference_type,
        "reference_id": reference_id,
        "metadata": metadata or {},
        "created_at": now,
    }
    db.activity_history.insert_one(activity)
    connection_manager.publish_personal(user_id, {
        "type": "activity.created",
        "activity": {
            "id": activity["_id"],
            "action": action,
            "title": title,
            "description": description,
            "reference_type": reference_type,
            "reference_id": reference_id,
            "metadata": metadata or {},
            "created_at": now.isoformat(),
        },
    })
    return activity
