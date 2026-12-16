import asyncio
import json
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.core.realtime_updates import publish_request_updates
from app.core.security import create_access_token
from app.core.websocket_manager import ConnectionManager
from app.main import app


class RealtimeRoutingTests(unittest.TestCase):
    def test_private_changes_only_target_the_owner(self):
        with patch("app.core.realtime_updates.connection_manager") as manager:
            publish_request_updates("POST", "/favorites", "owner")
        manager.publish_personal.assert_any_call("owner", {"type": "data.changed", "resource": "favorites"})
        manager.publish_public.assert_not_called()
        manager.publish_broadcast.assert_not_called()
        manager.publish_admin.assert_not_called()

    def test_public_and_administrative_changes_use_separate_channels(self):
        with patch("app.core.realtime_updates.connection_manager") as manager:
            publish_request_updates("PATCH", "/admin/scores/{score_id}/validate", "admin")
        manager.publish_public.assert_called_once_with({"type": "data.changed", "resource": "rankings"})
        manager.publish_admin.assert_called_once_with({"type": "data.changed", "resource": "admin.scores"})
        manager.publish_personal.assert_not_called()

    def test_account_changes_notify_only_the_affected_account(self):
        with patch("app.core.realtime_updates.connection_manager") as manager:
            publish_request_updates("PATCH", "/admin/users/{user_id}/status", "admin", "player")
        manager.publish_personal.assert_called_once_with("player", {"type": "data.changed", "resource": "account"})
        manager.publish_public.assert_not_called()
        manager.publish_broadcast.assert_not_called()


class RealtimeDeliveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_published_wiki_update_reaches_guest_and_signed_in_user(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "admin", "status": "active", "role": "admin"}
        articles = MagicMock()
        articles.find_one.return_value = None
        token = create_access_token("admin", "admin")

        async def open_socket(path):
            incoming, outgoing = asyncio.Queue(), asyncio.Queue()
            scope = {
                "type": "websocket", "asgi": {"version": "3.0"}, "scheme": "ws",
                "path": path, "raw_path": path.encode(), "query_string": b"",
                "headers": [], "client": ("127.0.0.1", 1), "server": ("test", 80),
                "subprotocols": [],
            }
            task = asyncio.create_task(app(scope, incoming.get, outgoing.put))
            await incoming.put({"type": "websocket.connect"})
            self.assertEqual((await asyncio.wait_for(outgoing.get(), 2))["type"], "websocket.accept")
            return incoming, outgoing, task

        with (
            patch("app.main.db", SimpleNamespace(users=users)),
            patch("app.core.dependencies.db", SimpleNamespace(users=users)),
            patch("app.api.v1.admin.db", SimpleNamespace(wiki_articles=articles)),
        ):
            guest = await open_socket("/ws/public")
            signed_in = await open_socket("/ws")
            await signed_in[0].put({"type": "websocket.receive", "text": json.dumps({"type": "authenticate", "token": token})})
            self.assertEqual(json.loads((await asyncio.wait_for(signed_in[1].get(), 2))["text"])["type"], "authenticated")
            body = json.dumps({
                "title": "Articulo de prueba", "slug": "prueba", "category": "Universo",
                "content": "Contenido", "status": "published",
            }).encode()
            incoming, outgoing = asyncio.Queue(), asyncio.Queue()
            await incoming.put({"type": "http.request", "body": body, "more_body": False})
            scope = {
                "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
                "http_version": "1.1", "method": "POST", "scheme": "http",
                "path": "/api/v1/admin/wiki/articles", "raw_path": b"/api/v1/admin/wiki/articles",
                "query_string": b"", "headers": [
                    (b"content-type", b"application/json"),
                    (b"authorization", f"Bearer {token}".encode()),
                ],
                "client": ("127.0.0.1", 1), "server": ("test", 80),
            }
            await asyncio.wait_for(app(scope, incoming.get, outgoing.put), 3)
            self.assertEqual((await outgoing.get())["status"], 201)
            expected = {"type": "data.changed", "resource": "wiki"}
            for socket in (guest, signed_in):
                message = await asyncio.wait_for(socket[1].get(), 2)
                self.assertEqual(json.loads(message["text"]), expected)
                await socket[0].put({"type": "websocket.disconnect", "code": 1000})
                await asyncio.wait_for(socket[2], 2)

    async def test_guests_receive_only_public_changes_and_admins_receive_admin_changes(self):
        manager = ConnectionManager()

        class Socket:
            def __init__(self):
                self.messages = []

            async def accept(self):
                pass

            async def send_json(self, message):
                self.messages.append(message)

        guest, player, admin = Socket(), Socket(), Socket()
        await manager.connect_public(guest)
        await manager.connect("player", player)
        await manager.connect("admin", admin, "admin")
        public = {"type": "data.changed", "resource": "wiki"}
        private = {"type": "data.changed", "resource": "favorites"}
        restricted = {"type": "data.changed", "resource": "admin.reports"}
        await manager.broadcast_public(public)
        await manager.send_personal("player", private)
        await manager.broadcast_admin(restricted)
        self.assertEqual(guest.messages, [public])
        self.assertEqual(player.messages, [public, private])
        self.assertEqual(admin.messages, [public, restricted])

    async def test_successful_api_mutation_notifies_the_authenticated_owner(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "owner", "status": "active", "role": "user"}
        articles = MagicMock()
        articles.find_one.return_value = {"_id": "article-1"}
        favorites = MagicMock()
        database = SimpleNamespace(wiki_articles=articles, favorites=favorites)
        token = create_access_token("owner", "user")
        body = json.dumps({"target_type": "article", "target_id": "article-1"}).encode()
        incoming, outgoing = asyncio.Queue(), asyncio.Queue()
        await incoming.put({"type": "http.request", "body": body, "more_body": False})
        scope = {
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
            "http_version": "1.1", "method": "POST", "scheme": "http",
            "path": "/api/v1/favorites", "raw_path": b"/api/v1/favorites", "query_string": b"",
            "headers": [(b"content-type", b"application/json"), (b"authorization", f"Bearer {token}".encode())],
            "client": ("127.0.0.1", 1), "server": ("test", 80),
        }
        with (
            patch("app.core.dependencies.db", SimpleNamespace(users=users)),
            patch("app.api.v1.social.db", database),
            patch("app.core.realtime_updates.connection_manager") as manager,
        ):
            await asyncio.wait_for(app(scope, incoming.get, outgoing.put), 3)
        self.assertEqual((await outgoing.get())["status"], 201)
        manager.publish_personal.assert_any_call("owner", {"type": "data.changed", "resource": "favorites"})
        manager.publish_public.assert_not_called()

    async def test_failed_api_mutation_does_not_notify(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "owner", "status": "active", "role": "user"}
        articles = MagicMock()
        articles.find_one.return_value = None
        token = create_access_token("owner", "user")
        body = json.dumps({"target_type": "article", "target_id": "missing"}).encode()
        incoming, outgoing = asyncio.Queue(), asyncio.Queue()
        await incoming.put({"type": "http.request", "body": body, "more_body": False})
        scope = {
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
            "http_version": "1.1", "method": "POST", "scheme": "http",
            "path": "/api/v1/favorites", "raw_path": b"/api/v1/favorites", "query_string": b"",
            "headers": [(b"content-type", b"application/json"), (b"authorization", f"Bearer {token}".encode())],
            "client": ("127.0.0.1", 1), "server": ("test", 80),
        }
        with (
            patch("app.core.dependencies.db", SimpleNamespace(users=users)),
            patch("app.api.v1.social.db", SimpleNamespace(wiki_articles=articles)),
            patch("app.core.realtime_updates.connection_manager") as manager,
        ):
            await asyncio.wait_for(app(scope, incoming.get, outgoing.put), 3)
        self.assertEqual((await outgoing.get())["status"], 404)
        manager.publish_personal.assert_not_called()
        manager.publish_public.assert_not_called()
