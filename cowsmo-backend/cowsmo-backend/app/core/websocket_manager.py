import asyncio
import logging
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


def _report_delivery_error(future):
    if not future.cancelled():
        error = future.exception()
        if error is not None:
            logger.error("Error al distribuir una actualización WebSocket", exc_info=(type(error), error, error.__traceback__))


class ConnectionManager:
    def __init__(self):
        self._connections: dict[str, set[WebSocket]] = {}
        self._roles: dict[WebSocket, str] = {}
        self._public_connections: set[WebSocket] = set()
        self._loop: asyncio.AbstractEventLoop | None = None

    async def connect(self, user_id: str, websocket: WebSocket, role: str = "user", accepted: bool = False):
        if not accepted:
            await websocket.accept()
        self._loop = asyncio.get_running_loop()
        self._connections.setdefault(user_id, set()).add(websocket)
        self._roles[websocket] = role

    async def connect_public(self, websocket: WebSocket):
        await websocket.accept()
        self._loop = asyncio.get_running_loop()
        self._public_connections.add(websocket)

    def disconnect_public(self, websocket: WebSocket):
        self._public_connections.discard(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket):
        self._roles.pop(websocket, None)
        connections = self._connections.get(user_id)
        if not connections:
            return
        connections.discard(websocket)
        if not connections:
            self._connections.pop(user_id, None)

    async def close_user_connections(self, user_id: str):
        for websocket in list(self._connections.get(user_id, set())):
            self.disconnect(user_id, websocket)
            try:
                await websocket.close(code=1008, reason="Authorization changed")
            except (WebSocketDisconnect, RuntimeError, OSError):
                pass

    def disconnect_user(self, user_id: str):
        loop = self._loop
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(
                self.close_user_connections(user_id), loop
            ).add_done_callback(_report_delivery_error)

    async def send_personal(self, user_id: str, message: dict):
        connections = list(self._connections.get(user_id, set()))
        for websocket in connections:
            try:
                await websocket.send_json(message)
            except (WebSocketDisconnect, RuntimeError, OSError):
                self.disconnect(user_id, websocket)

    def publish_personal(self, user_id: str, message: dict):
        loop = self._loop
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(self.send_personal(user_id, message), loop).add_done_callback(_report_delivery_error)

    def publish_broadcast(self, message: dict):
        loop = self._loop
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(self.broadcast(message), loop).add_done_callback(_report_delivery_error)

    def publish_public(self, message: dict):
        loop = self._loop
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(self.broadcast_public(message), loop).add_done_callback(_report_delivery_error)

    def publish_admin(self, message: dict):
        loop = self._loop
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(self.broadcast_admin(message), loop).add_done_callback(_report_delivery_error)

    async def broadcast(self, message: dict):
        tasks = [self.send_personal(user_id, message) for user_id in list(self._connections)]
        if tasks:
            await asyncio.gather(*tasks)

    async def broadcast_admin(self, message: dict):
        for user_id, connections in list(self._connections.items()):
            for websocket in list(connections):
                if self._roles.get(websocket) == "admin":
                    try:
                        await websocket.send_json(message)
                    except (WebSocketDisconnect, RuntimeError, OSError):
                        self.disconnect(user_id, websocket)

    async def broadcast_public(self, message: dict):
        await self.broadcast(message)
        for websocket in list(self._public_connections):
            try:
                await websocket.send_json(message)
            except (WebSocketDisconnect, RuntimeError, OSError):
                self.disconnect_public(websocket)


connection_manager = ConnectionManager()
