from fastapi import APIRouter, Depends, Response, Query, Path
from bson import ObjectId

from app.services.user_service import UserService
from app.schemas.user_schema import UserCreate, UserLogin, UserUpdate
from app.ultils.dependencies import get_current_user
from app.core.exceptions import AppException

router = APIRouter(prefix="/users", tags=["Users"])

user_service = UserService()


# =========================
# REGISTER
# =========================
@router.post("/register")
def register(user: UserCreate):
    return user_service.register(user)


# =========================
# LOGIN
# =========================
@router.post("/login")
def login(user: UserLogin, response: Response):
    return user_service.login(user, response)


# =========================
# GET CURRENT USER PROFILE
# =========================
@router.get("/me")
def get_profile(current_user=Depends(get_current_user)):
    """Lấy thông tin của chính user đang đăng nhập"""
    return user_service.get_user(current_user["user_id"])


# =========================
# GET USER BY ID
# =========================
@router.get("/{user_id}")
def get_user_by_id(
        user_id: str = Path(..., min_length=24, max_length=24)
):
    """Lấy thông tin user theo ID cụ thể"""
    if not ObjectId.is_valid(user_id):
        raise AppException("Invalid user id format. Must be 24 hex characters", 400)

    return user_service.get_user(user_id)


# =========================
# GET ALL USERS
# =========================
@router.get("/")
def get_all_users(
        page: int = Query(1, ge=1),
        limit: int = Query(10, le=100)
):
    return user_service.get_all_users(page, limit)


# =========================
# UPDATE CURRENT USER
# =========================
@router.put("/me")
def update_me(data: UserUpdate, current_user=Depends(get_current_user)):
    return user_service.update_user(current_user["user_id"], data)


# =========================
# DELETE CURRENT USER
# =========================
@router.delete("/me")
def delete_me(current_user=Depends(get_current_user)):
    return user_service.delete_user(current_user["user_id"])


# =========================
# LOGOUT
# =========================
@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logged out"}