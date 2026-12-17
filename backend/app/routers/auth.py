import logging
import time

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..schemas import (ChangePasswordIn, ForgotPasswordIn, LoginIn, ProfileUpdate, ResetPasswordIn,
                       SignupIn, TokenOut, UserOut)
from ..security import (DUMMY_HASH, create_token, decode_token, hash_password, password_fingerprint,
                        verify_password)

router = APIRouter(prefix="/auth", tags=["Auth"])
log = logging.getLogger("mediguard.auth")

# Simple in-memory brute-force protection (per email+IP, single process). Use Redis for multi-worker deploys.
_FAILS: dict[str, list[float]] = {}
MAX_FAILS, WINDOW_SECONDS = 5, 15 * 60


def _key(request: Request, email: str) -> str:
    return f"{email}|{request.client.host if request.client else 'unknown'}"


def _recent_fails(key: str) -> list[float]:
    cutoff = time.time() - WINDOW_SECONDS
    _FAILS[key] = [t for t in _FAILS.get(key, []) if t > cutoff]
    return _FAILS[key]


@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def signup(body: SignupIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == body.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.")
    user = User(name=body.name, email=body.email, phone=body.phone, password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.")
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, request: Request, db: Session = Depends(get_db)):
    key = _key(request, body.email)
    if len(_recent_fails(key)) >= MAX_FAILS:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Too many failed attempts. Please try again in 15 minutes.")
    user = db.scalar(select(User).where(User.email == body.email))
    ok = verify_password(body.password, user.password_hash if user else DUMMY_HASH)
    if not user or not ok or not user.is_active:
        _recent_fails(key).append(time.time())
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password.")
    _FAILS.pop(key, None)
    minutes = settings.REMEMBER_ME_EXPIRE_MINUTES if body.remember_me else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    return TokenOut(access_token=create_token(user.id, minutes), expires_in=minutes * 60,
                    user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(body: ProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if body.name is not None:
        user.name = body.name
    if body.phone is not None:
        user.phone = body.phone
    db.commit()
    db.refresh(user)
    return user


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(body: ChangePasswordIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect.")
    user.password_hash = hash_password(body.new_password)
    db.commit()


@router.post("/forgot-password")
def forgot_password(body: ForgotPasswordIn, db: Session = Depends(get_db)):
    """Always returns the same message (does not reveal whether the email exists).
    Email delivery is NOT implemented: in development the reset token is returned in the response;
    in production plug your email provider in where indicated."""
    resp: dict = {"message": "If an account exists for this email, a password reset link has been sent."}
    user = db.scalar(select(User).where(User.email == body.email))
    if user and user.is_active:
        token = create_token(user.id, settings.RESET_TOKEN_EXPIRE_MINUTES, "reset",
                             {"pwd": password_fingerprint(user.password_hash)})
        if settings.is_dev:
            resp["dev_reset_token"] = token
        else:
            log.warning("Password reset requested but no email provider is configured (TODO: send email).")
    return resp


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(body: ResetPasswordIn, db: Session = Depends(get_db)):
    bad = HTTPException(status.HTTP_400_BAD_REQUEST, "This reset link is invalid or has expired.")
    try:
        payload = decode_token(body.token, "reset")
        user = db.get(User, int(payload["sub"]))
    except (ValueError, KeyError):
        raise bad
    if not user or payload.get("pwd") != password_fingerprint(user.password_hash):
        raise bad
    user.password_hash = hash_password(body.new_password)
    db.commit()
