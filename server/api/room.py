from flask import Blueprint, request
from services.room_service import RoomService
from utils.response import success, error

room_bp = Blueprint('room', __name__)
room_service = RoomService()


@room_bp.route('/rooms', methods=['POST'])
def create_room():
    """创建房间"""
    data = request.get_json()
    if not data:
        return error('请求数据无效')

    name = data.get('name', '').strip()
    room_type = data.get('type', 'temporary')
    creator_nickname = data.get('creator_nickname', '').strip()
    password = data.get('password')
    description = data.get('description')

    if not creator_nickname:
        return error('创建者昵称不能为空')

    room, msg = room_service.create_room(
        name=name,
        room_type=room_type,
        creator_nickname=creator_nickname,
        password=password,
        description=description
    )

    if not room:
        return error(msg)

    return success(room, msg)


@room_bp.route('/rooms/<code>', methods=['GET'])
def get_room(code):
    """获取房间信息"""
    room, msg = room_service.get_room_info(code)
    if not room:
        return error(msg)

    return success(room, msg)


@room_bp.route('/rooms/<code>/verify', methods=['POST'])
def verify_password(code):
    """验证房间密码"""
    data = request.get_json()
    password = data.get('password', '') if data else ''

    valid, msg = room_service.verify_password(code, password)
    if not valid:
        return error(msg)

    return success(None, msg)


@room_bp.route('/rooms/<code>', methods=['DELETE'])
def delete_room(code):
    """删除房间"""
    data = request.get_json()
    if not data:
        return error('请求数据无效')

    requester_nickname = data.get('requester_nickname', '').strip()
    if not requester_nickname:
        return error('请求者昵称不能为空')

    success_flag, msg = room_service.delete_room(code, requester_nickname)
    if not success_flag:
        return error(msg)

    return success(None, msg)
