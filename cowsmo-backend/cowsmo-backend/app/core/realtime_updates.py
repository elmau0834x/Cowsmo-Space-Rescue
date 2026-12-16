from app.core.websocket_manager import connection_manager


def publish_request_updates(method: str, route: str, user_id: str | None, target_user_id: str | None = None):
    public = set()
    authenticated = set()
    personal = set()
    admin = set()

    if route == "/admin/wiki/articles" and method == "POST":
        public.add("wiki")
    elif route == "/admin/seasons" and method == "POST":
        public.add("rankings")
    elif route == "/admin/scores/{score_id}/validate" and method == "PATCH":
        public.add("rankings")
        admin.add("admin.scores")
    elif route == "/game/progress" and method == "PUT":
        personal.update(("progress", "achievements", "profile"))
    elif route == "/game/scores" and method == "POST":
        admin.add("admin.scores")
    elif route == "/profiles/me" and method == "PATCH":
        personal.add("profile")
        public.add("rankings")
    elif route in {"/favorites", "/favorites/{favorite_id}"}:
        personal.update(("favorites", "social"))
    elif route == "/notifications/{notification_id}/read":
        personal.add("notifications")
    elif route in {"/auth/register", "/admin/users/{user_id}/role", "/admin/users/{user_id}/status"}:
        admin.add("admin.users")
        if target_user_id:
            connection_manager.publish_personal(target_user_id, {"type": "data.changed", "resource": "account"})
    elif route in {
        "/social/posts",
        "/social/posts/{post_id}",
        "/social/posts/{post_id}/like",
        "/social/posts/{post_id}/hide",
        "/admin/social/posts",
        "/admin/social/posts/{post_id}",
    }:
        if route != "/social/posts/{post_id}/hide":
            authenticated.add("social")
            admin.update(("admin.social", "admin.conduct"))
        personal.add("social")
    elif route == "/social/posts/{post_id}/comments":
        admin.add("admin.conduct")
        personal.add("profile")
    elif route in {"/social/posts/{post_id}/report", "/admin/social/reports/{report_id}/resolve"}:
        admin.update(("admin.reports", "admin.conduct"))

    for resource in public:
        connection_manager.publish_public({"type": "data.changed", "resource": resource})
    for resource in authenticated:
        connection_manager.publish_broadcast({"type": "data.changed", "resource": resource})
    for resource in admin:
        connection_manager.publish_admin({"type": "data.changed", "resource": resource})
    if user_id:
        for resource in personal:
            connection_manager.publish_personal(user_id, {"type": "data.changed", "resource": resource})
