from __future__ import annotations
import hashlib
import hmac
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.config import get_settings
from app.db import connect

router = APIRouter()
_bearer = HTTPBearer(auto_error=False)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Credentials(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)


def _err(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"error": {"code": code, "message": message, "status": status}})


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)


def _token(user_id: int, email: str) -> dict:
    s = get_settings()
    exp = datetime.now(timezone.utc) + timedelta(hours=s.JWT_TTL_HOURS)
    token = jwt.encode({"sub": str(user_id), "email": email, "exp": exp}, s.JWT_SECRET, algorithm="HS256")
    return {"token": token, "email": email}


def current_user_id(creds: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> int:
    if creds is None:
        raise _err(401, "UNAUTHORIZED", "Login required.")
    try:
        payload = jwt.decode(creds.credentials, get_settings().JWT_SECRET, algorithms=["HS256"])
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise _err(401, "UNAUTHORIZED", "Invalid or expired token.")


@router.post("/auth/register", status_code=201)
async def register(body: Credentials) -> dict:
    email = body.email.strip().lower()
    if not _EMAIL_RE.match(email):
        raise _err(422, "INVALID_EMAIL", "Enter a valid email address.")
    try:
        with connect() as conn:
            cur = conn.execute("INSERT INTO users (email, password_hash) VALUES (?, ?)", (email, hash_password(body.password)))
            user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        raise _err(409, "EMAIL_TAKEN", "An account with this email already exists.")
    return _token(user_id, email)  # type: ignore[arg-type]


@router.post("/auth/login")
async def login(body: Credentials) -> dict:
    email = body.email.strip().lower()
    with connect() as conn:
        row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    if row is None or not verify_password(body.password, row["password_hash"]):
        raise _err(401, "INVALID_CREDENTIALS", "Wrong email or password.")
    return _token(row["id"], email)
