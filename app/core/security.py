import asyncio
from concurrent.futures import ThreadPoolExecutor
import argon2
from argon2 import PasswordHasher, exceptions
from jose import jwt, JWTError
from datetime import datetime, timedelta

from app.core.config import settings

# ====================== THREAD POOL CHO ARGON2 ======================
executor = ThreadPoolExecutor(max_workers=5)

# ====================== ARGON2 CONFIG (THAM SỐ NHẸ CHO DEV) ======================
ph = PasswordHasher(
    time_cost=2,
    memory_cost=16384,  # 16 MiB - phù hợp máy dev Windows
    parallelism=1,
    hash_len=32,
    salt_len=16,
    type=argon2.low_level.Type.ID
)


def hash_password(password: str) -> str:
    """Hash password bằng Argon2id"""
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    try:
        ph.verify(hashed_password, plain_password)
        return True
    except (exceptions.VerifyMismatchError, exceptions.InvalidHashError):
        return False
    except Exception:
        return False


def check_needs_rehash(hashed_password: str) -> bool:
    """Kiểm tra có cần rehash không"""
    if not hashed_password or not hashed_password.startswith("$argon2"):
        return True
    try:
        return ph.check_needs_rehash(hashed_password)
    except Exception:
        return True


# ====================== JWT TOKEN ======================
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=2)
    to_encode.update({"exp": expire})

    # Sửa lỗi ở đây: Dùng giá trị mặc định nếu settings không có ALGORITHM
    algorithm = getattr(settings, 'ALGORITHM', 'HS256')

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=algorithm)


def decode_access_token(token: str):
    try:
        algorithm = getattr(settings, 'ALGORITHM', 'HS256')
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[algorithm]
        )
        return payload
    except JWTError:
        return None