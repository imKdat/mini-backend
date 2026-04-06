from bson import ObjectId
from app.repositories.user_repo import UserRepository
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    check_needs_rehash
)
from app.core.exceptions import AppException
from fastapi import Response


class UserService:

    def __init__(self):
        self.user_repo = UserRepository()

    def register(self, user):
        existing = self.user_repo.find_by_email(user.email)
        if existing:
            raise AppException("Email already exists", 400)

        hashed_pw = hash_password(user.password)

        user_data = {
            "email": user.email,
            "name": user.name,
            "password": hashed_pw
        }

        result = self.user_repo.create_user(user_data)

        return {
            "id": str(result.inserted_id),
            "email": user.email,
            "name": user.name
        }

    def login(self, user, response: Response):
        db_user = self.user_repo.find_by_email(user.email)

        if not db_user:
            raise AppException("Invalid email", 401)

        if not verify_password(user.password, db_user.get("password")):
            raise AppException("Wrong password", 401)

        # Tự động nâng cấp hash nếu cần
        if check_needs_rehash(db_user.get("password")):
            new_hash = hash_password(user.password)
            self.user_repo.update_user(str(db_user["_id"]), {"password": new_hash})

        token = create_access_token({
            "user_id": str(db_user["_id"])
        })

        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            secure=False,        # Đổi thành True khi deploy HTTPS
            samesite="lax"
        )

        return {"message": "Login success"}

    def get_user(self, user_id: str):
        """Lấy thông tin user theo user_id (string)"""
        if not user_id or not ObjectId.is_valid(user_id):
            raise AppException("Invalid user id format", 400)

        user = self.user_repo.find_by_id(user_id)

        if not user:
            raise AppException("User not found", 404)

        return {
            "id": user.get("id"),
            "email": user.get("email"),
            "name": user.get("name")
        }

    def get_all_users(self, page: int, limit: int):
        skip = (page - 1) * limit
        users = self.user_repo.find_all(skip, limit)

        result = []
        for user in users:
            result.append({
                "id": str(user.get("_id")),
                "email": user.get("email"),
                "name": user.get("name")
            })

        return {
            "page": page,
            "limit": limit,
            "data": result
        }

    def update_user(self, user_id, data):
        update_data = {}

        if data.name is not None:
            update_data["name"] = data.name

        if data.password is not None:
            update_data["password"] = hash_password(data.password)

        if not update_data:
            raise AppException("No data to update", 400)

        updated = self.user_repo.update_user(user_id, update_data)

        if not updated:
            raise AppException("User not found", 404)

        return {"message": "User updated successfully"}

    def delete_user(self, user_id: str):
        deleted = self.user_repo.delete_user(user_id)

        if not deleted:
            raise AppException("User not found", 404)

        return {"message": "User deleted successfully"}