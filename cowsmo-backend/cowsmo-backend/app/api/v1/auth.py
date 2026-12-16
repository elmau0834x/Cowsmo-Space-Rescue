from datetime import datetime, timedelta, timezone
import logging
import secrets
import smtplib
from uuid import uuid4
from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends, Request
from app.database.mongodb import db
from app.schemas import (RegisterRequest, LoginRequest, RefreshRequest, ChangePasswordRequest,
                        EmailActionRequest, OneTimeTokenRequest, PasswordResetRequest)
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, hash_token
)
from app.core.config import settings
from app.core.dependencies import get_current_user
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from app.core.account_mail import MailNotConfigured, account_email_is_configured, send_account_email
from app.core.websocket_manager import connection_manager
from app.core.rate_limiter import enforce_rate_limit

router = APIRouter(prefix="/auth", tags=["Autenticación"])
logger = logging.getLogger("cowsmo.auth")


def _new_action_token() -> str:
    return secrets.token_urlsafe(32)


def _send_verification_email(email: str, token: str) -> None:
    url = f"{settings.app_public_url.rstrip('/')}/verify-email#token={token}"
    send_account_email(email, "Verifica tu correo de Cowsmo",
                       f"Abre este enlace para verificar tu correo: {url}\n\nVence en {settings.email_verification_minutes} minutos.")


def _send_password_reset_email(email: str, token: str) -> None:
    url = f"{settings.app_public_url.rstrip('/')}/reset-password#token={token}"
    send_account_email(email, "Restablece tu contrasena de Cowsmo",
                       f"Abre este enlace para elegir una nueva contrasena: {url}\n\nVence en {settings.password_reset_minutes} minutos.")


def _send_verification_if_pending(email: str) -> None:
    user = db.users.find_one({"email": email, "email_verified": False})
    if not user:
        return
    now = datetime.now(timezone.utc)
    token = _new_action_token()
    result = db.users.update_one(
        {"_id": user["_id"], "email_verified": False},
        {"$set": {"email_verification": {
            "token_hash": hash_token(token),
            "expires_at": now + timedelta(minutes=settings.email_verification_minutes),
        }, "updated_at": now}},
    )
    if result.matched_count:
        try:
            _send_verification_email(email, token)
        except Exception as error:
            logger.warning("verification email send failed error_type=%s", type(error).__name__)


def _send_password_recovery_if_present(email: str) -> None:
    user = db.users.find_one({"email": email, "status": "active"})
    if not user:
        return
    now = datetime.now(timezone.utc)
    token = _new_action_token()
    result = db.users.update_one(
        {"_id": user["_id"], "status": "active"},
        {"$set": {"password_reset": {
            "token_hash": hash_token(token),
            "expires_at": now + timedelta(minutes=settings.password_reset_minutes),
        }, "updated_at": now}},
    )
    if result.matched_count:
        try:
            _send_password_reset_email(email, token)
        except Exception as error:
            logger.warning("password recovery email send failed error_type=%s", type(error).__name__)


@router.post("/register", status_code=201)
def register(data: RegisterRequest, request: Request):
    enforce_rate_limit(request, "register", include_ip=False)
    email = str(data.email).lower()
    if not account_email_is_configured():
        raise HTTPException(503, "El servicio de correo no esta configurado; no se creo la cuenta.")
    if db.users.find_one({"email": email}):
        raise HTTPException(409, "El correo ya está registrado")
    if db.profiles.find_one({"username": data.username}):
        raise HTTPException(409, "El nombre de usuario ya está ocupado")

    user_id = str(uuid4())
    now = datetime.now(timezone.utc)
    verification_token = _new_action_token()
    user = {
        "_id": user_id,
        "email": email,
        "password_hash": hash_password(data.password),
        "role": "user",
        "status": "active",
        "auth_version": 0,
        "email_verified": False,
        "email_verification": {
            "token_hash": hash_token(verification_token),
            "expires_at": now + timedelta(minutes=settings.email_verification_minutes),
        },
        "created_at": now,
        "updated_at": now,
    }
    try:
        db.users.insert_one(user)
        db.profiles.insert_one({
            "_id": str(uuid4()),
            "user_id": user_id,
            "username": data.username,
            "display_name": data.display_name,
            "biography": "",
            "preferences": {
                "language": "es",
                "theme": "system",
                "notifications_enabled": True,
            },
            "society_points": 100,
            "society_points_initialized": True,
            "equipped_frame": "spring",
            "featured_badges": [],
            "social_preferences": {
                "zone": "green",
                "country": "",
                "region": "",
                "language": "",
                "blocked_users": [],
                "interaction_notifications": True,
                "publication_privacy": "public",
                "content_filter": "standard",
            },
            "created_at": now,
            "updated_at": now,
        })
        _send_verification_email(email, verification_token)
    except DuplicateKeyError as error:
        db.users.delete_one({"_id": user_id})
        db.profiles.delete_one({"user_id": user_id})
        raise HTTPException(409, "El correo o el nombre de usuario ya esta en uso.") from error
    except Exception as error:
        db.users.delete_one({"_id": user_id})
        db.profiles.delete_one({"user_id": user_id})
        if isinstance(error, (MailNotConfigured, OSError, TimeoutError, smtplib.SMTPException)):
            logger.warning("registration verification email failed error_type=%s", type(error).__name__)
            raise HTTPException(503, "No se pudo solicitar el correo de verificacion; no se creo la cuenta.") from error
        raise
    return {"message": "Cuenta creada; el servidor de correo acepto la solicitud de verificacion.",
            "user_id": user_id, "role": "user", "email_verification_required": True}


@router.post("/email-verification")
def verify_email(data: OneTimeTokenRequest, request: Request):
    enforce_rate_limit(request, "verification", {"token": data.token}, include_ip=False)
    now = datetime.now(timezone.utc)
    user = db.users.find_one_and_update(
        {
            "email_verified": False,
            "email_verification.token_hash": hash_token(data.token),
            "email_verification.expires_at": {"$gt": now},
        },
        {"$set": {"email_verified": True, "updated_at": now}, "$unset": {"email_verification": ""}},
        return_document=ReturnDocument.AFTER,
    )
    if not user:
        raise HTTPException(400, "El enlace de verificacion no es valido o ya fue utilizado.")
    return {"message": "Correo verificado. Ya puedes iniciar sesion."}


@router.post("/email-verification/resend", status_code=202)
def resend_email_verification(data: EmailActionRequest, background_tasks: BackgroundTasks, request: Request):
    enforce_rate_limit(request, "verification_resend", {"account": str(data.email).lower()}, include_ip=False)
    if not account_email_is_configured():
        raise HTTPException(503, "El servicio de correo no esta configurado.")
    email = str(data.email).lower()
    background_tasks.add_task(_send_verification_if_pending, email)
    return {"message": "Si la cuenta requiere verificacion, podra usar un enlace por correo. La entrega no esta confirmada."}


@router.post("/password-recovery", status_code=202)
def request_password_recovery(data: EmailActionRequest, background_tasks: BackgroundTasks, request: Request):
    enforce_rate_limit(request, "recovery", {"account": str(data.email).lower()}, include_ip=False)
    if not account_email_is_configured():
        raise HTTPException(503, "El servicio de correo no esta configurado.")
    email = str(data.email).lower()
    background_tasks.add_task(_send_password_recovery_if_present, email)
    return {"message": "Si existe una cuenta activa para ese correo, podra continuar. La entrega no esta confirmada."}


@router.post("/password-reset")
def reset_password(data: PasswordResetRequest, request: Request):
    enforce_rate_limit(request, "password_reset", {"token": data.token}, include_ip=False)
    token_hash = hash_token(data.token)
    candidate = db.users.find_one({"password_reset.token_hash": token_hash}, {"_id": 1})
    if not candidate:
        raise HTTPException(400, "El enlace de recuperacion no es valido o ya fue utilizado.")
    now = datetime.now(timezone.utc)
    result = db.users.update_one(
        {"_id": candidate["_id"], "password_reset.token_hash": token_hash,
         "password_reset.expires_at": {"$gt": now}, "status": "active"},
        {"$set": {"password_hash": hash_password(data.new_password), "email_verified": True,
                   "updated_at": now}, "$inc": {"auth_version": 1},
         "$unset": {"password_reset": "", "email_verification": ""}},
    )
    if result.matched_count != 1:
        raise HTTPException(400, "El enlace de recuperacion no es valido o ya fue utilizado.")
    db.refresh_sessions.update_many(
        {"user_id": candidate["_id"], "revoked_at": None},
        {"$set": {"revoked_at": now}},
    )
    connection_manager.disconnect_user(candidate["_id"])
    return {"message": "Contrasena actualizada. Inicia sesion con la nueva contrasena."}


@router.post("/login")
def login(data: LoginRequest, request: Request):
    enforce_rate_limit(request, "login", {"account": str(data.email).lower()}, include_ip=False)
    user = db.users.find_one({"email": str(data.email).lower()})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(401, "Correo o contraseña incorrectos")
    if user["status"] != "active":
        raise HTTPException(403, "La cuenta no está activa")

    # Legacy accounts without this field remain usable; only explicitly unverified accounts are blocked.
    if user.get("email_verified") is False:
        raise HTTPException(403, "Verify your email before signing in.")

    now = datetime.now(timezone.utc)
    refresh = create_refresh_token()
    session_id = str(uuid4())
    db.refresh_sessions.insert_one({
        "_id": session_id,
        "user_id": user["_id"],
        "device_id": data.device_id,
        "device_name": data.device_name,
        "platform": data.platform,
        "auth_version": user.get("auth_version", 0),
        "token_hash": hash_token(refresh),
        "expires_at": now + timedelta(days=settings.refresh_token_days),
        "revoked_at": None,
        "created_at": now,
    })
    return {
        "access_token": create_access_token(user["_id"], user["role"], user.get("auth_version", 0)),
        "refresh_token": refresh,
        "token_type": "bearer",
        "expires_in": settings.access_token_minutes * 60,
        "user": {"id": user["_id"], "email": user["email"], "role": user["role"],
                 "email_verified": user.get("email_verified", True)},
    }


@router.post("/change-password")
def change_password(data: ChangePasswordRequest, request: Request, user=Depends(get_current_user)):
    enforce_rate_limit(request, "password_change", {"account": user["_id"]}, include_ip=False)
    account = db.users.find_one({"_id": user["_id"]})
    if not account:
        raise HTTPException(404, "Cuenta no encontrada")
    if not verify_password(data.current_password, account["password_hash"]):
        raise HTTPException(400, "La contraseña actual es incorrecta")
    if verify_password(data.new_password, account["password_hash"]):
        raise HTTPException(400, "La nueva contraseña debe ser diferente a la actual")

    now = datetime.now(timezone.utc)
    result = db.users.update_one(
        {"_id": user["_id"], "password_hash": account["password_hash"]},
        {"$set": {
            "password_hash": hash_password(data.new_password),
            "updated_at": now,
        }, "$inc": {"auth_version": 1}, "$unset": {"password_reset": ""}},
    )
    if not result.matched_count:
        raise HTTPException(409, "La contraseña cambió en otra solicitud. Intenta de nuevo.")
    db.refresh_sessions.update_many(
        {"user_id": user["_id"], "revoked_at": None},
        {"$set": {"revoked_at": now}},
    )
    connection_manager.disconnect_user(user["_id"])
    return {"message": "Contraseña actualizada. Inicia sesión nuevamente."}


@router.post("/refresh")
def refresh_token(data: RefreshRequest, request: Request):
    enforce_rate_limit(request, "refresh", {"session": hash_token(data.refresh_token)}, include_ip=False)
    token_hash = hash_token(data.refresh_token)
    session = db.refresh_sessions.find_one({"token_hash": token_hash, "revoked_at": None})
    now = datetime.now(timezone.utc)
    if not session or session["expires_at"] <= now:
        raise HTTPException(401, "Refresh token inválido o expirado")
    user = db.users.find_one({"_id": session["user_id"], "status": "active"})
    if not user:
        raise HTTPException(401, "Cuenta no disponible")
    if user.get("email_verified") is False:
        raise HTTPException(401, "Cuenta no disponible")
    if session.get("auth_version", 0) != user.get("auth_version", 0):
        raise HTTPException(401, "Sesion invalidada; inicia sesion nuevamente")

    new_refresh = create_refresh_token()
    rotation = db.refresh_sessions.update_one(
        {
            "_id": session["_id"],
            "token_hash": token_hash,
            "revoked_at": None,
            "expires_at": {"$gt": now},
        },
        {"$set": {"token_hash": hash_token(new_refresh),
                   "expires_at": now + timedelta(days=settings.refresh_token_days),
                   "auth_version": user.get("auth_version", 0)}}
    )
    if rotation.matched_count != 1 or rotation.modified_count != 1:
        raise HTTPException(401, "Refresh token invalid or expired")
    return {
        "access_token": create_access_token(user["_id"], user["role"], user.get("auth_version", 0)),
        "refresh_token": new_refresh,
        "token_type": "bearer",
        "expires_in": settings.access_token_minutes * 60,
    }


@router.post("/logout")
def logout(data: RefreshRequest, request: Request):
    enforce_rate_limit(request, "logout", {"session": hash_token(data.refresh_token)}, include_ip=False)
    db.refresh_sessions.update_one(
        {"token_hash": hash_token(data.refresh_token), "revoked_at": None},
        {"$set": {"revoked_at": datetime.now(timezone.utc)}}
    )
    return {"message": "Sesión cerrada"}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {"id": user["_id"], "email": user["email"], "role": user["role"],
            "status": user["status"], "email_verified": user.get("email_verified", True)}
