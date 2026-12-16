import unittest
import asyncio
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from app.api.v1.admin import router as admin_router, update_user_role, update_user_status
from app.core.websocket_manager import ConnectionManager
from app.api.v1.social import delete_favorite
from app.schemas import RoleUpdate, StatusUpdate


class AuthorizationBoundaryTests(unittest.TestCase):
    def test_admin_users_route_rejects_user_role(self):
        route = next(route for route in admin_router.routes if route.path == "/admin/users")
        role_guard = route.dependant.dependencies[0].call

        with self.assertRaises(HTTPException) as error:
            role_guard({"_id": "user-1", "role": "user"})

        self.assertEqual(error.exception.status_code, 403)

    def test_admin_users_route_accepts_admin_role(self):
        route = next(route for route in admin_router.routes if route.path == "/admin/users")
        role_guard = route.dependant.dependencies[0].call
        admin = {"_id": "admin-1", "role": "admin"}

        self.assertIs(role_guard(admin), admin)

    def test_favorite_deletion_is_scoped_to_the_authenticated_user(self):
        from types import SimpleNamespace
        from unittest.mock import MagicMock, patch

        favorites = MagicMock()
        favorites.delete_one.return_value.deleted_count = 0
        with patch("app.api.v1.social.db", SimpleNamespace(favorites=favorites)):
            with self.assertRaises(HTTPException) as error:
                delete_favorite("favorite-owned-by-another-user", user={"_id": "user-1"})

        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(
            favorites.delete_one.call_args.args[0],
            {"_id": "favorite-owned-by-another-user", "user_id": "user-1"},
        )


class AuthorizationSessionInvalidationTests(unittest.IsolatedAsyncioTestCase):
    class Socket:
        def __init__(self):
            self.closed = None

        async def accept(self):
            pass

        async def close(self, code, reason):
            self.closed = (code, reason)

    async def test_role_change_closes_existing_websocket_session(self):
        manager = ConnectionManager()
        socket = self.Socket()
        await manager.connect("player-1", socket, role="admin")
        users = MagicMock()
        users.update_one.return_value.matched_count = 1

        with (
            patch("app.api.v1.admin.db", SimpleNamespace(users=users)),
            patch("app.api.v1.admin.connection_manager", manager),
        ):
            update_user_role("player-1", RoleUpdate(role="user"), admin={"_id": "root", "role": "admin"})
            await asyncio.sleep(0.01)

        self.assertEqual(socket.closed, (1008, "Authorization changed"))
        self.assertNotIn("player-1", manager._connections)

    async def test_account_deactivation_closes_existing_websocket_session(self):
        manager = ConnectionManager()
        socket = self.Socket()
        await manager.connect("player-1", socket, role="user")
        users = MagicMock()
        users.update_one.return_value.matched_count = 1
        sessions = MagicMock()

        with (
            patch("app.api.v1.admin.db", SimpleNamespace(users=users, refresh_sessions=sessions)),
            patch("app.api.v1.admin.connection_manager", manager),
        ):
            update_user_status("player-1", StatusUpdate(status="disabled"), admin={"_id": "root", "role": "admin"})
            await asyncio.sleep(0.01)

        sessions.update_many.assert_called_once()
        self.assertEqual(socket.closed, (1008, "Authorization changed"))
        self.assertNotIn("player-1", manager._connections)


if __name__ == "__main__":
    unittest.main()
