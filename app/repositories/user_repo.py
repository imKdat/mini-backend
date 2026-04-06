from bson import ObjectId
from bson.errors import InvalidId

from app.db.db import db

class UserRepository:

    def __init__(self):
        self.collection = db["users"]

    def create_user(self, user_data: dict):
        return self.collection.insert_one(user_data)

    def find_by_email(self, email: str):
        return self.collection.find_one({"email": email})

    def find_by_id(self, user_id: str):
        """Tìm user theo ID và trả về với field 'id' (string)"""
        try:
            obj_id = ObjectId(user_id)
            user = self.collection.find_one({"_id": obj_id})

            if user:
                # Chuyển _id thành string và thêm field "id" cho dễ dùng
                user["id"] = str(user["_id"])
                del user["_id"]          # Xóa _id gốc để trả về sạch
                return user
            return None

        except (InvalidId, Exception):
            return None

    def find_all(self, skip: int, limit: int):
        return self.collection.find().skip(skip).limit(limit)

    def update_user(self, user_id: str, update_data: dict):
        try:
            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            return result.modified_count > 0
        except Exception:
            return False

    def delete_user(self, user_id: str):
        try:
            result = self.collection.delete_one(
                {"_id": ObjectId(user_id)}
            )
            return result.deleted_count > 0
        except Exception:
            return False