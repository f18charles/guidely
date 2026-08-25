from __future__ import annotations

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import db_models
from db import get_db
from services.auth import TokenError, decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> db_models.User:
    if credentials is None:
        raise HTTPException(401, "Not authenticated")

    try:
        payload = decode_access_token(credentials.credentials)
    except TokenError as e:
        raise HTTPException(401, str(e)) from e

    user = db.get(db_models.User, int(payload["sub"]))
    if user is None:
        raise HTTPException(401, "User no longer exists")

    return user


async def require_admin(user: db_models.User = Depends(get_current_user)) -> db_models.User:
    if user.role != "admin":
        raise HTTPException(403, "Admin role required for this action")
    return user
