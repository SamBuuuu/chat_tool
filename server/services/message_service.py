from models.message import MessageModel
from models.user import UserModel
from utils.validators import validate_message_content


class MessageService:
    """消息服务"""

    @staticmethod
    def create_message(room_id, user_id, content, msg_type='text', image_url=None, mention_user_id=None):
        """创建消息"""
        # 文字消息需要验证内容
        if msg_type == 'text':
            valid, msg = validate_message_content(content)
            if not valid:
                return None, msg

        message = MessageModel.create(
            room_id=room_id,
            user_id=user_id,
            content=content,
            msg_type=msg_type,
            image_url=image_url,
            mention_user_id=mention_user_id
        )

        return message, '消息发送成功'

    @staticmethod
    def get_room_messages(room_id, page=1, page_size=None):
        """获取房间消息"""
        return MessageModel.get_room_messages(room_id, page, page_size)

    @staticmethod
    def get_latest_messages(room_id, limit=50):
        """获取最新消息"""
        return MessageModel.get_latest_messages(room_id, limit)

    @staticmethod
    def format_message(message, current_user_id=None):
        """格式化消息"""
        if not message:
            return None

        formatted = {
            'id': message['id'],
            'room_id': message['room_id'],
            'user_id': message['user_id'],
            'nickname': message.get('nickname', '未知用户'),
            'content': message['content'],
            'msg_type': message['msg_type'],
            'image_url': message.get('image_url'),
            'mention_user_id': message.get('mention_user_id'),
            'created_at': message['created_at'].strftime('%Y-%m-%d %H:%M:%S') if message.get('created_at') else None
        }

        # 如果有@用户，获取被@用户信息
        if formatted['mention_user_id']:
            mentioned_user = UserModel.get_by_id(formatted['mention_user_id'])
            if mentioned_user:
                formatted['mention_nickname'] = mentioned_user['nickname']

        return formatted
