import random
import string
from datetime import datetime
from .database import get_db_cursor
from config import Config


class RoomModel:
    """房间数据模型"""

    @staticmethod
    def generate_code():
        """生成房间码"""
        length = Config.ROOM_CODE_LENGTH
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choices(chars, k=length))

    @staticmethod
    def create(name, room_type, creator_nickname, password=None, description=None):
        """创建房间"""
        code = RoomModel.generate_code()

        # 确保房间码唯一
        with get_db_cursor() as cursor:
            while True:
                cursor.execute("SELECT id FROM rooms WHERE code = %s AND deleted_at IS NULL", (code,))
                if not cursor.fetchone():
                    break
                code = RoomModel.generate_code()

            cursor.execute(
                """INSERT INTO rooms (code, name, type, password, creator_nickname, max_members, description)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (code, name, room_type, password, creator_nickname, Config.MAX_ROOM_MEMBERS, description)
            )
            room_id = cursor.lastrowid

        return RoomModel.get_by_id(room_id)

    @staticmethod
    def get_by_id(room_id):
        """根据ID获取房间"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM rooms WHERE id = %s AND deleted_at IS NULL",
                (room_id,)
            )
            return cursor.fetchone()

    @staticmethod
    def get_by_code(code):
        """根据房间码获取房间"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM rooms WHERE code = %s AND deleted_at IS NULL",
                (code,)
            )
            return cursor.fetchone()

    @staticmethod
    def delete(room_id):
        """删除房间（软删除）"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE rooms SET deleted_at = %s WHERE id = %s",
                (datetime.now(), room_id)
            )
            return cursor.rowcount > 0

    @staticmethod
    def hard_delete(room_id):
        """硬删除房间及关联数据"""
        with get_db_cursor() as cursor:
            # 删除消息
            cursor.execute("DELETE FROM messages WHERE room_id = %s", (room_id,))
            # 删除用户
            cursor.execute("DELETE FROM users WHERE room_id = %s", (room_id,))
            # 删除房间
            cursor.execute("DELETE FROM rooms WHERE id = %s", (room_id,))
            return cursor.rowcount > 0

    @staticmethod
    def update(room_id, **kwargs):
        """更新房间信息"""
        allowed_fields = {'name', 'password', 'description', 'max_members'}
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not updates:
            return False

        set_clause = ', '.join([f"`{k}` = %s" for k in updates.keys()])
        values = list(updates.values()) + [room_id]

        with get_db_cursor() as cursor:
            cursor.execute(
                f"UPDATE rooms SET {set_clause} WHERE id = %s AND deleted_at IS NULL",
                values
            )
            return cursor.rowcount > 0

    @staticmethod
    def get_temporary_rooms():
        """获取所有临时房间"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM rooms WHERE type = 'temporary' AND deleted_at IS NULL ORDER BY created_at DESC"
            )
            return cursor.fetchall()

    @staticmethod
    def verify_password(code, password):
        """验证房间密码"""
        room = RoomModel.get_by_code(code)
        if not room:
            return False
        if room['password'] is None:
            return True
        return room['password'] == password
