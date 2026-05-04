from .database import get_db_cursor
from config import Config


class MessageModel:
    """消息数据模型"""

    @staticmethod
    def create(room_id, user_id, content, msg_type='text', image_url=None, mention_user_id=None):
        """创建消息"""
        with get_db_cursor() as cursor:
            cursor.execute(
                """INSERT INTO messages (room_id, user_id, content, msg_type, image_url, mention_user_id)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (room_id, user_id, content, msg_type, image_url, mention_user_id)
            )
            message_id = cursor.lastrowid

        return MessageModel.get_by_id(message_id)

    @staticmethod
    def get_by_id(message_id):
        """根据ID获取消息"""
        with get_db_cursor() as cursor:
            cursor.execute(
                """SELECT m.*, u.nickname 
                   FROM messages m 
                   LEFT JOIN users u ON m.user_id = u.id 
                   WHERE m.id = %s""",
                (message_id,)
            )
            return cursor.fetchone()

    @staticmethod
    def get_room_messages(room_id, page=1, page_size=None):
        """获取房间消息列表（分页）"""
        if page_size is None:
            page_size = Config.MESSAGE_PAGE_SIZE

        offset = (page - 1) * page_size

        with get_db_cursor() as cursor:
            # 获取总数
            cursor.execute(
                "SELECT COUNT(*) as total FROM messages WHERE room_id = %s",
                (room_id,)
            )
            total = cursor.fetchone()['total']

            # 获取消息列表
            cursor.execute(
                """SELECT m.*, u.nickname 
                   FROM messages m 
                   LEFT JOIN users u ON m.user_id = u.id 
                   WHERE m.room_id = %s 
                   ORDER BY m.created_at DESC 
                   LIMIT %s OFFSET %s""",
                (room_id, page_size, offset)
            )
            messages = cursor.fetchall()

        return {
            'messages': list(reversed(messages)),  # 按时间正序返回
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }

    @staticmethod
    def get_latest_messages(room_id, limit=50):
        """获取房间最新消息"""
        with get_db_cursor() as cursor:
            cursor.execute(
                """SELECT m.*, u.nickname 
                   FROM messages m 
                   LEFT JOIN users u ON m.user_id = u.id 
                   WHERE m.room_id = %s 
                   ORDER BY m.created_at DESC 
                   LIMIT %s""",
                (room_id, limit)
            )
            messages = cursor.fetchall()

        return list(reversed(messages))

    @staticmethod
    def delete_by_room(room_id):
        """删除房间所有消息"""
        with get_db_cursor() as cursor:
            cursor.execute("DELETE FROM messages WHERE room_id = %s", (room_id,))
            return cursor.rowcount

    @staticmethod
    def get_mentioned_messages(user_id, room_id):
        """获取@某用户的消息"""
        with get_db_cursor() as cursor:
            cursor.execute(
                """SELECT m.*, u.nickname 
                   FROM messages m 
                   LEFT JOIN users u ON m.user_id = u.id 
                   WHERE m.mention_user_id = %s AND m.room_id = %s
                   ORDER BY m.created_at DESC""",
                (user_id, room_id)
            )
            return cursor.fetchall()
