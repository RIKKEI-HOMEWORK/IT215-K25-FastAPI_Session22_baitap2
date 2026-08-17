import os
import time

import bcrypt
import jwt
from dotenv import load_dotenv


load_dotenv()

MEDCARE_SECRET_KEY = os.getenv("MEDCARE_SECRET_KEY")

if not MEDCARE_SECRET_KEY:
    raise RuntimeError(
        "MEDCARE_SECRET_KEY chưa được cấu hình trong file .env"
    )


ALGORITHM = "HS256"

# 20 phút
ACCESS_TOKEN_EXPIRE_SECONDS = 20 * 60


def hash_password(password: str) -> str:
    """
    Hash password bằng bcrypt.
    Bcrypt tự tạo salt ngẫu nhiên.
    """

    hashed = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    """
    So sánh password người dùng nhập
    với bcrypt hash trong database.
    """

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def create_access_token(username: str, role: str) -> str:
    """
    Tạo JWT với:
    sub
    role
    iat
    exp

    Token sống 20 phút.
    """

    now = int(time.time())

    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + ACCESS_TOKEN_EXPIRE_SECONDS
    }

    token = jwt.encode(
        payload,
        MEDCARE_SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def decode_access_token(token: str) -> dict:
    """
    Giải mã và kiểm tra chữ ký JWT.
    """

    return jwt.decode(
        token,
        MEDCARE_SECRET_KEY,
        algorithms=[ALGORITHM]
    )