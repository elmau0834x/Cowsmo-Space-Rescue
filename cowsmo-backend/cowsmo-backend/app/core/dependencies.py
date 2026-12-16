from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt import InvalidTokenError
from app.core.security import decode_access_token
from app.database.mongodb import db

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticación requerida")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")
        user = db.users.find_one({"_id": user_id})
        if (
            not user
            or user.get("status") != "active"
            or user.get("email_verified") is False
            or payload.get("auth_version", 0) != user.get("auth_version", 0)
        ):
            raise HTTPException(status_code=401, detail="Cuenta inexistente o inactiva")
        request.state.realtime_user_id = user["_id"]
        request.state.realtime_route = request.scope["route"].path
        request.state.realtime_target_user_id = request.path_params.get("user_id")
        return user
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")


def require_roles(*roles: str):
    def dependency(user=Depends(get_current_user)):
        if user.get("role") not in roles:
            raise HTTPException(status_code=403, detail="No tienes permisos para esta operación")
        return user
    return dependency
