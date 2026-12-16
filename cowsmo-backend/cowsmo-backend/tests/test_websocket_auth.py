import asyncio
import json
import time
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import jwt
from app.core.config import settings
from app.core.security import create_access_token
from app.core.websocket_manager import ConnectionManager
from app.main import app


class WebSocketAuthenticationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        limiter = patch("app.main.enforce_rate_limit")
        limiter.start()
        self.addCleanup(limiter.stop)

    async def open_socket(self, path="/ws", query=b""):
        incoming, outgoing = asyncio.Queue(), asyncio.Queue()
        scope = {
            "type": "websocket",
            "asgi": {"version": "3.0", "spec_version": "2.4"},
            "scheme": "ws",
            "path": path,
            "raw_path": path.encode(),
            "query_string": query,
            "headers": [],
            "client": ("127.0.0.1", 1),
            "server": ("test", 80),
            "subprotocols": [],
        }
        task = asyncio.create_task(app(scope, incoming.get, outgoing.put))
        await incoming.put({"type": "websocket.connect"})
        accepted = await asyncio.wait_for(outgoing.get(), timeout=2)
        self.assertEqual(accepted["type"], "websocket.accept")
        return incoming, outgoing, task

    async def receive_json(self, outgoing):
        frame = await asyncio.wait_for(outgoing.get(), timeout=2)
        self.assertEqual(frame["type"], "websocket.send")
        return json.loads(frame["text"])

    async def test_valid_token_authenticates_before_registering_private_connection(self):
        manager = ConnectionManager()
        users = MagicMock()
        users.find_one.return_value = {"_id": "player-1", "status": "active", "role": "user"}
        incoming, outgoing, task = await self.open_socket()

        with (
            patch("app.main.db", SimpleNamespace(users=users)),
            patch("app.main.connection_manager", manager),
        ):
            await incoming.put({"type": "websocket.receive", "text": json.dumps({
                "type": "authenticate", "token": create_access_token("player-1", "user"),
            })})
            response = await self.receive_json(outgoing)
            self.assertEqual(response["type"], "authenticated")
            self.assertEqual(set(manager._connections), {"player-1"})
            await incoming.put({"type": "websocket.receive", "text": json.dumps({"type": "ping"})})
            self.assertEqual(await self.receive_json(outgoing), {"type": "pong"})
            await incoming.put({"type": "websocket.disconnect", "code": 1000})
            await asyncio.wait_for(task, timeout=2)

    async def test_connection_closes_when_access_token_expires(self):
        manager = ConnectionManager()
        users = MagicMock()
        users.find_one.return_value = {"_id": "player-1", "status": "active", "role": "user"}
        with (
            patch("app.main.db", SimpleNamespace(users=users)),
            patch("app.main.connection_manager", manager),
            patch("app.main.decode_access_token", return_value={"sub": "player-1", "exp": time.time() + 0.1}),
        ):
            incoming, outgoing, task = await self.open_socket()
            await incoming.put({"type": "websocket.receive", "text": json.dumps({"type": "authenticate", "token": "opaque"})})
            self.assertEqual((await self.receive_json(outgoing))["type"], "authenticated")
            response = await self.receive_json(outgoing)
            closed = await asyncio.wait_for(outgoing.get(), timeout=2)
            await asyncio.wait_for(task, timeout=2)
        self.assertEqual(response, {"type": "auth.error", "message": "Authentication rejected"})
        self.assertEqual((closed["type"], closed["code"]), ("websocket.close", 1008))
        self.assertEqual(manager._connections, {})

    async def test_access_token_from_before_password_reset_is_rejected(self):
        manager = ConnectionManager()
        users = MagicMock()
        users.find_one.return_value = {
            "_id": "player-1", "status": "active", "role": "user", "auth_version": 2,
        }
        with (
            patch("app.main.db", SimpleNamespace(users=users)),
            patch("app.main.connection_manager", manager),
            patch("app.main.decode_access_token", return_value={
                "sub": "player-1", "exp": time.time() + 10, "auth_version": 1,
            }),
        ):
            incoming, outgoing, task = await self.open_socket()
            await incoming.put({"type": "websocket.receive", "text": json.dumps({
                "type": "authenticate", "token": "old-access-token",
            })})
            response = await self.receive_json(outgoing)
            closed = await asyncio.wait_for(outgoing.get(), timeout=2)
            await asyncio.wait_for(task, timeout=2)
        self.assertEqual(response["type"], "auth.error")
        self.assertEqual((closed["type"], closed["code"]), ("websocket.close", 1008))
        self.assertEqual(manager._connections, {})

    async def test_private_event_and_business_message_are_rejected_before_authentication(self):
        manager = ConnectionManager()
        incoming, outgoing, task = await self.open_socket()

        with (
            patch("app.main.db", SimpleNamespace(users=MagicMock())),
            patch("app.main.connection_manager", manager),
        ):
            await manager.send_personal("player-1", {"type": "private.test"})
            self.assertTrue(outgoing.empty())
            self.assertEqual(manager._connections, {})
            await incoming.put({"type": "websocket.receive", "text": json.dumps({"type": "private.test"})})
            response = await self.receive_json(outgoing)
            self.assertEqual(response["type"], "auth.error")
            closed = await asyncio.wait_for(outgoing.get(), timeout=2)
            self.assertEqual((closed["type"], closed["code"]), ("websocket.close", 1008))
            await asyncio.wait_for(task, timeout=2)
            self.assertEqual(manager._connections, {})

    async def test_missing_authentication_times_out_and_closes(self):
        with patch("app.main.WEBSOCKET_AUTH_TIMEOUT_SECONDS", 0.01):
            incoming, outgoing, task = await self.open_socket()
            await asyncio.sleep(0.03)
            response = await self.receive_json(outgoing)
            closed = await asyncio.wait_for(outgoing.get(), timeout=2)
            self.assertEqual(response["type"], "auth.error")
            self.assertEqual((closed["type"], closed["code"]), ("websocket.close", 1008))
            await asyncio.wait_for(task, timeout=2)

    async def test_invalid_and_expired_tokens_are_rejected_without_details(self):
        expired_token = jwt.encode({
            "sub": "player-1",
            "type": "access",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        }, settings.secret_key, algorithm="HS256")
        tokens = ["not-a-jwt", expired_token]
        for token in tokens:
            with self.subTest(token="expired" if token == expired_token else "invalid"):
                users = MagicMock()
                with (
                    patch("app.main.db", SimpleNamespace(users=users)),
                    patch("app.main.connection_manager", ConnectionManager()),
                ):
                    incoming, outgoing, task = await self.open_socket()
                    await incoming.put({"type": "websocket.receive", "text": json.dumps({
                        "type": "authenticate", "token": token,
                    })})
                    response = await self.receive_json(outgoing)
                    closed = await asyncio.wait_for(outgoing.get(), timeout=2)
                self.assertEqual(response, {"type": "auth.error", "message": "Authentication rejected"})
                self.assertEqual((closed["type"], closed["code"]), ("websocket.close", 1008))
                users.find_one.assert_not_called()
                await asyncio.wait_for(task, timeout=2)

    async def test_query_token_is_ignored(self):
        manager = ConnectionManager()
        users = MagicMock()
        with (
            patch("app.main.db", SimpleNamespace(users=users)),
            patch("app.main.connection_manager", manager),
            patch("app.main.WEBSOCKET_AUTH_TIMEOUT_SECONDS", 0.01),
        ):
            incoming, outgoing, task = await self.open_socket(query=b"token=legacy-token")
            await asyncio.sleep(0.03)
            response = await self.receive_json(outgoing)
            closed = await asyncio.wait_for(outgoing.get(), timeout=2)
        self.assertEqual(response["type"], "auth.error")
        self.assertEqual((closed["type"], closed["code"]), ("websocket.close", 1008))
        users.find_one.assert_not_called()
        await asyncio.wait_for(task, timeout=2)

    async def test_public_channel_remains_unauthenticated_and_operational(self):
        manager = ConnectionManager()
        with patch("app.main.connection_manager", manager):
            incoming, outgoing, task = await self.open_socket("/ws/public")
            self.assertEqual(len(manager._public_connections), 1)
            await manager.broadcast_public({"type": "public.test"})
            self.assertEqual(await self.receive_json(outgoing), {"type": "public.test"})
            await incoming.put({"type": "websocket.receive", "text": json.dumps({"type": "ping"})})
            self.assertEqual(await self.receive_json(outgoing), {"type": "pong"})
            await incoming.put({"type": "websocket.disconnect", "code": 1000})
            await asyncio.wait_for(task, timeout=2)
        self.assertEqual(manager._public_connections, set())


if __name__ == "__main__":
    unittest.main()
