from models.user import UserModel
from models.room import RoomModel
from utils.validators import validate_nickname


class UserService:
    """用户服务"""

    @staticmethod
    def join_room(nickname, room_code, socket_id, password=None):
        """用户加入房间"""
        # 验证昵称
        valid, msg = validate_nickname(nickname)
        if not valid:
            return None, msg

        # 获取房间
        room = RoomModel.get_by_code(room_code)
        if not room:
            return None, '房间不存在'

        # 验证密码
        if room['password'] and room['password'] != password:
            return None, '房间密码错误'

        # 检查房间人数
        online_count = UserModel.get_online_count(room['id'])
        if online_count >= room['max_members']:
            return None, '房间人数已满'

        # 创建或更新用户
        user = UserModel.create(
            nickname=nickname.strip(),
            room_id=room['id'],
            socket_id=socket_id
        )

        return user, '加入成功'

    @staticmethod
    def leave_room(socket_id):
        """用户离开房间"""
        user = UserModel.get_by_socket_id(socket_id)
        if not user:
            return None, '用户不存在'

        UserModel.set_offline(user['id'])
        return user, '已离开房间'

    @staticmethod
    def get_user_by_socket_id(socket_id):
        """根据socket_id获取用户"""
        return UserModel.get_by_socket_id(socket_id)

    @staticmethod
    def get_user_by_id(user_id):
        """根据ID获取用户"""
        return UserModel.get_by_id(user_id)

    @staticmethod
    def get_online_users(room_id):
        """获取房间在线用户"""
        return UserModel.get_online_users(room_id)

    @staticmethod
    def get_online_count(room_id):
        """获取在线用户数量"""
        return UserModel.get_online_count(room_id)

    @staticmethod
    def update_nickname(user_id, nickname):
        """更新用户昵称"""
        valid, msg = validate_nickname(nickname)
        if not valid:
            return False, msg

        UserModel.update_nickname(user_id, nickname.strip())
        return True, '昵称更新成功'

    @staticmethod
    def set_offline_by_socket(socket_id):
        """根据socket_id设置用户离线"""
        return UserModel.set_offline_by_socket(socket_id)

    @staticmethod
    def clear_socket_id(socket_id):
        """清除socket_id，但不设置用户离线"""
        return UserModel.clear_socket_id(socket_id)

    @staticmethod
    def has_active_connection(user_id):
        """检查用户是否有活跃连接"""
        return UserModel.has_active_connection(user_id)

    @staticmethod
    def update_last_active(user_id):
        """更新用户最后活跃时间"""
        return UserModel.update_last_active(user_id)

    @staticmethod
    def check_nickname_available(nickname, room_id):
        """检查昵称是否可用"""
        return not UserModel.check_nickname_exists(nickname, room_id)
