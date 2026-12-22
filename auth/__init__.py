import os
import jwt
import time
import bcrypt
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")
# A guessable secret lets anyone sign their own admin token
if not JWT_SECRET or len(JWT_SECRET) < 32 or JWT_SECRET.startswith("change-me"):
    raise ValueError("Set JWT_SECRET to a random string of at least 32 characters. See .env.example.")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24


def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "iat": int(time.time()),
        "exp": int(time.time()) + JWT_EXPIRY_HOURS * 3600,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


from typing import Optional

def verify_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
