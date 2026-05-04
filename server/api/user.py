from flask import Blueprint, request
from services.user_service import UserService
from utils.response import success, error

user_bp = Blueprint('user', __name__)
user_service = UserService()


@user_bp.route('/rooms/<code>/users', methods=['GET'])
def get_room_users(code):
    """获取房间在线用户列表"""
    from services.room_service import RoomService
    room, msg = RoomService.get_room_by_code(code)
    if not room:
        return error(msg)

    users = user_service.get_online_users(room['id'])
    return success(users, '获取成功')


@user_bp.route('/users/<int:user_id>/nickname', methods=['PUT'])
def update_nickname(user_id):
    """更新用户昵称"""
    data = request.get_json()
    if not data:
        return error('请求数据无效')

    nickname = data.get('nickname', '').strip()
    if not nickname:
        return error('昵称不能为空')

    success_flag, msg = user_service.update_nickname(user_id, nickname)
    if not success_flag:
        return error(msg)

    return success(None, msg)
