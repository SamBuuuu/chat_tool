from flask import Blueprint, request
from services.message_service import MessageService
from services.room_service import RoomService
from utils.response import success, error, paginate

message_bp = Blueprint('message', __name__)
message_service = MessageService()


@message_bp.route('/rooms/<code>/messages', methods=['GET'])
def get_room_messages(code):
    """获取房间历史消息"""
    room, msg = RoomService.get_room_by_code(code)
    if not room:
        return error(msg)

    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 50, type=int)

    # 限制每页数量
    if page_size > 100:
        page_size = 100

    result = message_service.get_room_messages(room['id'], page, page_size)

    # 格式化消息
    formatted_messages = [
        message_service.format_message(msg) for msg in result['messages']
    ]

    return paginate(
        formatted_messages,
        result['total'],
        result['page'],
        result['page_size']
    )
