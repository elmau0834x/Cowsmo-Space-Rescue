from contextlib import asynccontextmanager
import asyncio
import logging
import time
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi import WebSocket, WebSocketDisconnect
from starlette.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from jwt import InvalidTokenError
from pymongo.errors import DuplicateKeyError, PyMongoError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.core.config import settings
from app.core.account_mail import account_email_is_configured
from app.core.security import decode_access_token
from app.core.websocket_manager import connection_manager
from app.core.realtime_updates import publish_request_updates
from app.core.rate_limiter import enforce_rate_limit
from app.database.mongodb import client as mongo_client, db, check_mongodb, check_rate_limiter_storage, create_indexes
from app.database.mysql import engine as mysql_engine, check_mysql
from app.api.v1 import auth, profiles, public, game, rankings, admin, social

logger = logging.getLogger("cowsmo.api")


def _dependency_transition(app, name: str, available: bool, error_type: str | None = None) -> None:
    previous = app.state.dependency_status.get(name)
    app.state.dependency_status[name] = available
    if previous is available:
        return
    if available:
        logger.info("dependency available name=%s", name)
    else:
        logger.warning("dependency unavailable name=%s error_type=%s", name, error_type or "not_ready")


async def _initialize_mongo_indexes(app, shutdown_event: asyncio.Event) -> None:
    delay = 1
    while not shutdown_event.is_set():
        try:
            await run_in_threadpool(check_mongodb)
            await run_in_threadpool(create_indexes)
        except Exception as error:
            app.state.mongo_indexes_ready = False
            _dependency_transition(app, "mongodb_indexes", False, type(error).__name__)
            try:
                await asyncio.wait_for(shutdown_event.wait(), timeout=delay)
            except asyncio.TimeoutError:
                delay = min(delay * 2, 30)
        else:
            app.state.mongo_indexes_ready = True
            _dependency_transition(app, "mongodb_indexes", True)
            return


async def _probe_dependency(app, name: str, probe) -> bool:
    try:
        available = bool(await run_in_threadpool(probe))
    except Exception as error:
        _dependency_transition(app, name, False, type(error).__name__)
        return False
    _dependency_transition(app, name, available)
    return available


async def readiness_report(app) -> tuple[bool, dict[str, str]]:
    mongo_ok = await _probe_dependency(app, "mongodb", check_mongodb)
    mysql_ok = await _probe_dependency(app, "mysql", check_mysql)
    indexes_ok = bool(getattr(app.state, "mongo_indexes_ready", False))
    _dependency_transition(app, "mongodb_indexes", indexes_ok)

    if mongo_ok and indexes_ok:
        limiter_ok = await _probe_dependency(app, "rate_limiter", check_rate_limiter_storage)
    else:
        limiter_ok = False
        _dependency_transition(app, "rate_limiter", False, "mongodb_or_indexes_not_ready")

    services = {
        "mongodb": "available" if mongo_ok else "unavailable",
        "mysql": "available" if mysql_ok else "unavailable",
        "mongodb_indexes": "ready" if indexes_ok else "not_ready",
        "rate_limiter": "available" if limiter_ok else "unavailable",
        "email_configuration": "configured" if account_email_is_configured() else "not_configured",
    }
    return mongo_ok and mysql_ok and indexes_ok and limiter_ok, services


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Las operaciones de base de datos usan clientes síncronos.
    app.state.mongo_indexes_ready = False
    app.state.dependency_status = {}
    shutdown_event = asyncio.Event()
    initializer = asyncio.create_task(_initialize_mongo_indexes(app, shutdown_event))
    logger.info("backend process started")
    try:
        yield
    finally:
        shutdown_event.set()
        initializer.cancel()
        await asyncio.gather(initializer, return_exceptions=True)
        await run_in_threadpool(mysql_engine.dispose)
        await run_in_threadpool(mongo_client.close)
        logger.info("backend process stopped")


app = FastAPI(
    title=settings.app_name,
    description="API central del ecosistema Cowsmo: Space Rescue",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(DuplicateKeyError)
async def duplicate_key_error_handler(request: Request, error: DuplicateKeyError):
    logger.info("request conflict dependency=mongodb error_type=%s", type(error).__name__)
    return JSONResponse(status_code=409, content={"detail": "Conflicto con un registro existente."})


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, error: IntegrityError):
    logger.info("request conflict dependency=mysql error_type=%s", type(error).__name__)
    return JSONResponse(status_code=409, content={"detail": "Conflicto con los datos enviados."})


@app.exception_handler(PyMongoError)
async def mongodb_error_handler(request: Request, error: PyMongoError):
    logger.error("request dependency failed dependency=mongodb error_type=%s", type(error).__name__)
    return JSONResponse(status_code=503, content={"detail": "Servicio temporalmente no disponible."})


@app.exception_handler(SQLAlchemyError)
async def mysql_error_handler(request: Request, error: SQLAlchemyError):
    logger.error("request dependency failed dependency=mysql error_type=%s", type(error).__name__)
    return JSONResponse(status_code=503, content={"detail": "Servicio temporalmente no disponible."})


@app.exception_handler(Exception)
async def internal_error_handler(request: Request, error: Exception):
    logger.error("unhandled request error error_type=%s", type(error).__name__)
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor."})

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Retry-After"],
)

prefix = settings.api_v1_prefix
WEBSOCKET_AUTH_TIMEOUT_SECONDS = 5
RATE_LIMITED_HTTP_PATHS = {
    f"{prefix}/auth/register": "register",
    f"{prefix}/auth/login": "login",
    f"{prefix}/auth/refresh": "refresh",
    f"{prefix}/auth/logout": "logout",
    f"{prefix}/auth/email-verification": "verification",
    f"{prefix}/auth/email-verification/resend": "verification_resend",
    f"{prefix}/auth/password-recovery": "recovery",
    f"{prefix}/auth/password-reset": "password_reset",
    f"{prefix}/auth/change-password": "password_change",
}
app.include_router(auth.router, prefix=prefix)
app.include_router(profiles.router, prefix=prefix)
app.include_router(public.router, prefix=prefix)
app.include_router(game.router, prefix=prefix)
app.include_router(rankings.router, prefix=prefix)
app.include_router(admin.router, prefix=prefix)
app.include_router(social.router, prefix=prefix)


@app.middleware("http")
async def notify_realtime_changes(request, call_next):
    request.state.realtime_route = None
    operation = RATE_LIMITED_HTTP_PATHS.get(request.url.path) if request.method == "POST" else None
    if operation:
        try:
            await run_in_threadpool(enforce_rate_limit, request, operation)
        except HTTPException as error:
            headers = dict(error.headers or {})
            origin = request.headers.get("origin")
            if origin in settings.cors_origin_list:
                headers.update({
                    "Access-Control-Allow-Origin": origin,
                    "Access-Control-Allow-Credentials": "true",
                    "Access-Control-Expose-Headers": "Retry-After",
                    "Vary": "Origin",
                })
            return JSONResponse(
                status_code=error.status_code,
                content={"detail": error.detail},
                headers=headers,
            )
    response = await call_next(request)
    if request.method in {"POST", "PUT", "PATCH", "DELETE"} and 200 <= response.status_code < 300:
        if request.url.path.startswith(prefix):
            route = request.state.realtime_route or request.url.path
            if route.startswith(prefix):
                route = route[len(prefix):]
            publish_request_updates(
                request.method, route, getattr(request.state, "realtime_user_id", None),
                getattr(request.state, "realtime_target_user_id", None),
            )
    return response


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    try:
        await run_in_threadpool(enforce_rate_limit, websocket, "websocket_auth")
    except HTTPException:
        await websocket.accept()
        await websocket.send_json({"type": "auth.error", "message": "Connection temporarily unavailable"})
        await websocket.close(code=1013)
        return
    await websocket.accept()
    try:
        message = await asyncio.wait_for(
            websocket.receive_json(),
            timeout=WEBSOCKET_AUTH_TIMEOUT_SECONDS,
        )
    except WebSocketDisconnect:
        return
    except (asyncio.TimeoutError, TypeError, ValueError):
        await websocket.send_json({"type": "auth.error", "message": "Authentication required"})
        await websocket.close(code=1008)
        return

    if not isinstance(message, dict) or message.get("type") != "authenticate" or not isinstance(message.get("token"), str):
        await websocket.send_json({"type": "auth.error", "message": "Authentication required"})
        await websocket.close(code=1008)
        return

    try:
        payload = decode_access_token(message["token"])
        user_id = payload.get("sub")
        token_expires_at = payload.get("exp")
        token_auth_version = payload.get("auth_version", 0)
        if (
            not isinstance(user_id, str) or not user_id
            or isinstance(token_expires_at, bool)
            or not isinstance(token_expires_at, (int, float))
            or isinstance(token_auth_version, bool)
            or not isinstance(token_auth_version, int)
        ):
            raise InvalidTokenError("Subject missing")
        user = await run_in_threadpool(db.users.find_one, {"_id": user_id, "status": "active"})
        if (
            not user
            or user.get("email_verified") is False
            or token_auth_version != user.get("auth_version", 0)
        ):
            raise InvalidTokenError("Account unavailable")
    except PyMongoError as error:
        logger.warning("websocket authentication dependency unavailable error_type=%s", type(error).__name__)
        await websocket.send_json({"type": "auth.error", "message": "Service temporarily unavailable"})
        await websocket.close(code=1013)
        return
    except InvalidTokenError:
        logger.info("websocket authentication rejected")
        await websocket.send_json({"type": "auth.error", "message": "Authentication rejected"})
        await websocket.close(code=1008)
        return

    await connection_manager.connect(user_id, websocket, user.get("role", "user"), accepted=True)
    await websocket.send_json({
        "type": "authenticated",
        "role": user.get("role"),
        "message": "WebSocket authenticated",
    })
    try:
        while True:
            remaining = token_expires_at - time.time()
            if remaining <= 0:
                await websocket.send_json({"type": "auth.error", "message": "Authentication rejected"})
                await websocket.close(code=1008)
                break
            try:
                message = await asyncio.wait_for(websocket.receive_json(), timeout=remaining)
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "auth.error", "message": "Authentication rejected"})
                await websocket.close(code=1008)
                break
            if isinstance(message, dict) and message.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except (TypeError, ValueError):
        await websocket.close(code=1003)
    except WebSocketDisconnect:
        pass
    finally:
        connection_manager.disconnect(user_id, websocket)


@app.websocket("/ws/public")
async def public_websocket_endpoint(websocket: WebSocket):
    try:
        await run_in_threadpool(enforce_rate_limit, websocket, "websocket_public")
    except HTTPException:
        await websocket.accept()
        await websocket.send_json({"type": "connection.error", "message": "Connection temporarily unavailable"})
        await websocket.close(code=1013)
        return
    await connection_manager.connect_public(websocket)
    try:
        while True:
            message = await websocket.receive_json()
            if message.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    finally:
        connection_manager.disconnect_public(websocket)


@app.get("/", tags=["General"])
def root():
    return {"message": "Cowsmo Space Rescue API", "docs": "/docs", "version": "1.0.0"}


@app.get("/health/live", tags=["Health"])
def health_live():
    return JSONResponse(content={"status": "alive"}, headers={"Cache-Control": "no-store"})


@app.get("/health/ready", tags=["Health"])
@app.get(f"{prefix}/health", tags=["Health"], include_in_schema=False)
async def health_ready(request: Request):
    ready, services = await readiness_report(request.app)
    if ready and services["email_configuration"] == "configured":
        status = "ready"
    elif ready or any(value in {"available", "ready"} for value in services.values()):
        status = "degraded"
    else:
        status = "unavailable"
    return JSONResponse(
        status_code=200 if ready else 503,
        content={"status": status, "services": services},
        headers={"Cache-Control": "no-store"},
    )
