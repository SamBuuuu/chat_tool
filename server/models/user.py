from datetime import datetime
from .database import get_db_cursor


class UserModel:
    """用户数据模型"""

    @staticmethod
    def create(nickname, room_id, socket_id=None):
        """创建用户或重新上线"""
        with get_db_cursor() as cursor:
            # 检查用户是否已存在于该房间
            cursor.execute(
                "SELECT * FROM users WHERE nickname = %s AND room_id = %s",
                (nickname, room_id)
            )
            existing_user = cursor.fetchone()

            if existing_user:
                # 用户已存在，更新socket_id和在线状态
                cursor.execute(
                    """UPDATE users SET socket_id = %s, is_online = 1, 
                       last_active_at = %s, updated_at = %s
                       WHERE id = %s""",
                    (socket_id, datetime.now(), datetime.now(), existing_user['id'])
                )
                return UserModel.get_by_id(existing_user['id'])
            else:
                # 创建新用户
                cursor.execute(
                    """INSERT INTO users (nickname, room_id, socket_id, is_online)
                       VALUES (%s, %s, %s, 1)""",
                    (nickname, room_id, socket_id)
                )
                user_id = cursor.lastrowid
                return UserModel.get_by_id(user_id)

    @staticmethod
    def get_by_id(user_id):
        """根据ID获取用户"""
        with get_db_cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            return cursor.fetchone()

    @staticmethod
    def get_by_socket_id(socket_id):
        """根据socket_id获取用户"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM users WHERE socket_id = %s AND is_online = 1",
                (socket_id,)
            )
            return cursor.fetchone()

    @staticmethod
    def get_online_users(room_id):
        """获取房间在线用户列表"""
        with get_db_cursor() as cursor:
            cursor.execute(
                """SELECT * FROM users 
                   WHERE room_id = %s AND is_online = 1 
                   ORDER BY last_active_at DESC""",
                (room_id,)
            )
            return cursor.fetchall()

    @staticmethod
    def get_online_count(room_id):
        """获取房间在线用户数量"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) as count FROM users WHERE room_id = %s AND is_online = 1",
                (room_id,)
            )
            result = cursor.fetchone()
            return result['count'] if result else 0

    @staticmethod
    def set_offline(user_id):
        """设置用户离线"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE users SET is_online = 0, socket_id = NULL WHERE id = %s",
                (user_id,)
            )
            return cursor.rowcount > 0

    @staticmethod
    def set_offline_by_socket(socket_id):
        """根据socket_id设置用户离线"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE users SET is_online = 0, socket_id = NULL WHERE socket_id = %s",
                (socket_id,)
            )
            return cursor.rowcount > 0

    @staticmethod
    def clear_socket_id(socket_id):
        """清除socket_id，但不设置用户离线"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE users SET socket_id = NULL WHERE socket_id = %s",
                (socket_id,)
            )
            return cursor.rowcount > 0

    @staticmethod
    def has_active_connection(user_id):
        """检查用户是否有活跃连接"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT socket_id FROM users WHERE id = %s AND socket_id IS NOT NULL",
                (user_id,)
            )
            return cursor.fetchone() is not None

    @staticmethod
    def update_last_active(user_id):
        """更新用户最后活跃时间"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE users SET last_active_at = %s WHERE id = %s",
                (datetime.now(), user_id)
            )
            return cursor.rowcount > 0

    @staticmethod
    def update_socket_id(user_id, socket_id):
        """更新用户的socket_id"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE users SET socket_id = %s, is_online = 1 WHERE id = %s",
                (socket_id, user_id)
            )
            return cursor.rowcount > 0

    @staticmethod
    def update_nickname(user_id, nickname):
        """更新用户昵称"""
        with get_db_cursor() as cursor:
            cursor.execute(
                "UPDATE users SET nickname = %s WHERE id = %s",
                (nickname, user_id)
            )
            return cursor.rowcount > 0

    @staticmethod
    def delete_by_room(room_id):
        """删除房间所有用户"""
        with get_db_cursor() as cursor:
            cursor.execute("DELETE FROM users WHERE room_id = %s", (room_id,))
            return cursor.rowcount

    @staticmethod
    def check_nickname_exists(nickname, room_id):
        """检查昵称在房间内是否已存在"""
        with get_db_cursor() as cursor:
            cursor.execute(
                """SELECT id FROM users 
                   WHERE nickname = %s AND room_id = %s""",
                (nickname, room_id)
            )
            return cursor.fetchone() is not None
