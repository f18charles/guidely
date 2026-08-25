from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import db_models
import models.record as m
from db import get_db
from deps.auth_deps import get_current_user
from services.auth import create_access_token, hash_password, verify_password
from services import metrics_log

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=m.TokenResponse)
async def register(body: m.RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(db_models.User).filter(db_models.User.username == body.username).first()
    if existing is not None:
        raise HTTPException(409, f"Username '{body.username}' is already taken")

    # Bootstrap: the very first account created on a fresh install becomes
    # admin, so there's always at least one admin without needing a manual
    # DB edit or a separate seed script. Every subsequent signup is a
    # regular reader; an existing admin can be promoted directly in the DB.
    is_first_user = db.query(db_models.User).count() == 0
    role = "admin" if is_first_user else "reader"

    user = db_models.User(
        username=body.username,
        password_hash=hash_password(body.password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user_id=user.id, username=user.username, role=user.role)
    return m.TokenResponse(
        access_token=token,
        user=m.UserOut(id=user.id, username=user.username, role=user.role),
    )


@router.post("/login", response_model=m.TokenResponse)
async def login(body: m.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(db_models.User).filter(db_models.User.username == body.username).first()
    if user is None or not verify_password(body.password, user.password_hash):
        metrics_log.log_error("auth_failed_login", detail=body.username)
        # Deliberately identical message for "no such user" and "wrong
        # password" -- distinguishing them lets an attacker enumerate
        # valid usernames.
        raise HTTPException(401, "Incorrect username or password")

    token = create_access_token(user_id=user.id, username=user.username, role=user.role)
    return m.TokenResponse(
        access_token=token,
        user=m.UserOut(id=user.id, username=user.username, role=user.role),
    )


@router.get("/me", response_model=m.UserOut)
async def me(user: db_models.User = Depends(get_current_user)):
    return m.UserOut(id=user.id, username=user.username, role=user.role)
