from models.room import RoomModel
from utils.validators import validate_room_name, validate_room_type, validate_password


class RoomService:
    """房间服务"""

    @staticmethod
    def create_room(name, room_type, creator_nickname, password=None, description=None):
        """创建房间"""
        # 验证房间名称
        valid, msg = validate_room_name(name)
        if not valid:
            return None, msg

        # 验证房间类型
        valid, msg = validate_room_type(room_type)
        if not valid:
            return None, msg

        # 验证密码
        valid, msg = validate_password(password)
        if not valid:
            return None, msg

        # 创建房间
        room = RoomModel.create(
            name=name.strip(),
            room_type=room_type,
            creator_nickname=creator_nickname,
            password=password,
            description=description
        )

        return room, '房间创建成功'

    @staticmethod
    def get_room_by_code(code):
        """根据房间码获取房间"""
        if not code:
            return None, '房间码不能为空'

        room = RoomModel.get_by_code(code.strip().upper())
        if not room:
            return None, '房间不存在'

        return room, '获取成功'

    @staticmethod
    def delete_room(code, requester_nickname):
        """删除房间"""
        room = RoomModel.get_by_code(code)
        if not room:
            return False, '房间不存在'

        # 只有创建者可以删除房间
        if room['creator_nickname'] != requester_nickname:
            return False, '只有创建者可以删除房间'

        # 临时房间可以删除，固定房间也允许删除
        RoomModel.delete(room['id'])
        return True, '房间已删除'

    @staticmethod
    def verify_password(code, password):
        """验证房间密码"""
        room = RoomModel.get_by_code(code)
        if not room:
            return False, '房间不存在'

        if room['password'] and room['password'] != password:
            return False, '密码错误'

        return True, '密码验证成功'

    @staticmethod
    def get_room_info(code):
        """获取房间信息"""
        room = RoomModel.get_by_code(code)
        if not room:
            return None, '房间不存在'

        # 不返回密码
        room_info = {k: v for k, v in room.items() if k != 'password'}
        return room_info, '获取成功'
