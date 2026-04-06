from fastapi import Request
from app.core.security import decode_access_token
from app.core.exceptions import AppException

def get_current_user(request: Request):
    token = request.cookies.get("access_token")

    if not token:
        raise AppException("Not authenticated", 401)

    payload = decode_access_token(token)

    if not payload:
        raise AppException("Invalid token", 401)

    user_id = payload.get("user_id")

    if not user_id:
        raise AppException("Invalid token payload", 401)

    # ✅ GIỮ NGUYÊN DẠNG STRING, không convert sang ObjectId ở đây
    payload["user_id"] = str(user_id)   # đảm bảo là string

    return payload