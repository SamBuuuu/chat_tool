from datetime import datetime, timedelta
from flask_socketio import join_room, leave_room, emit
from flask import request
from services.room_service import RoomService
from services.user_service import UserService
from services.message_service import MessageService
from models.message import MessageModel
from models.user import UserModel
from models.database import get_db_cursor
from utils.logger import get_logger
import threading

logger = get_logger(__name__)

room_service = RoomService()
user_service = UserService()
message_service = MessageService()

# 用户超时时间（秒）
USER_TIMEOUT_SECONDS = 2400  # 40分钟


def format_datetime(obj):
    """将datetime对象转换为字符串"""
    if isinstance(obj, datetime):
        return obj.strftime('%Y-%m-%d %H:%M:%S')
    elif isinstance(obj, dict):
        return {k: format_datetime(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [format_datetime(item) for item in obj]
    return obj


def format_message(message):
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
    
    return formatted


def check_inactive_users(socketio):
    """检查不活跃的用户"""
    while True:
        try:
            timeout_threshold = datetime.now() - timedelta(seconds=USER_TIMEOUT_SECONDS)
            
            with get_db_cursor() as cursor:
                # 查找超时的用户
                cursor.execute(
                    """SELECT * FROM users 
                       WHERE is_online = 1 
                       AND (last_active_at < %s OR socket_id IS NULL)""",
                    (timeout_threshold,)
                )
                inactive_users = cursor.fetchall()
                
                for user in inactive_users:
                    # 设置用户离线
                    cursor.execute(
                        "UPDATE users SET is_online = 0 WHERE id = %s",
                        (user['id'],)
                    )
                    
                    # 通知房间内其他用户
                    if user.get('room_id'):
                        cursor.execute(
                            "SELECT code FROM rooms WHERE id = %s",
                            (user['room_id'],)
                        )
                        room = cursor.fetchone()
                        if room:
                            socketio.emit('user_left', {
                                'user': format_datetime(user),
                                'online_count': UserModel.get_online_count(user['room_id'])
                            }, room=room['code'])
                            
                            # 发送系统消息
                            system_msg = MessageModel.create(
                                room_id=user['room_id'],
                                user_id=user['id'],
                                content=f'{user["nickname"]} 因长时间未活跃已离线',
                                msg_type='system'
                            )
                            if system_msg:
                                socketio.emit('new_message', {
                                    'message': format_message(system_msg)
                                }, room=room['code'])
                    
                    logger.info(f'用户 {user["nickname"]} 因超时已离线')
                    
        except Exception as e:
            logger.error(f'检查不活跃用户时出错: {e}', exc_info=True)
        
        # 每60秒检查一次
        threading.sleep(60)


def register_events(socketio):
    """注册所有Socket.IO事件"""
    
    # 启动后台检查任务
    socketio.start_background_task(check_inactive_users, socketio)

    @socketio.on('connect')
    def handle_connect():
        logger.info(f'客户端连接: {request.sid}')

    @socketio.on('disconnect')
    def handle_disconnect():
        logger.info(f'客户端断开: {request.sid}')
        # 处理用户离线
        user = user_service.get_user_by_socket_id(request.sid)
        if user:
            room = room_service.get_room_by_code(user.get('room_code'))
            if room:
                leave_room(room['code'])
                # 清除当前socket_id，但不设置用户离线
                user_service.clear_socket_id(request.sid)
                
                # 检查用户是否还有其他活跃连接
                if not user_service.has_active_connection(user['id']):
                    user_service.set_offline(user['id'])
                    
                    # 发送系统消息
                    system_msg, _ = message_service.create_message(
                        room_id=room['id'],
                        user_id=user['id'],
                        content=f'{user["nickname"]} 离开了房间',
                        msg_type='system'
                    )

                    emit('user_left', {'user': user}, room=room['code'])
                    if system_msg:
                        emit('new_message', {
                            'message': message_service.format_message(system_msg)
                        }, room=room['code'])

    @socketio.on('join_room')
    def handle_join_room(data):
        """处理用户加入房间"""
        room_code = data.get('room_code', '').strip().upper()
        nickname = data.get('nickname', '').strip()
        password = data.get('password', '')

        if not room_code or not nickname:
            emit('error', {'message': '房间码和昵称不能为空'})
            return

        # 验证房间存在
        room, msg = room_service.get_room_by_code(room_code)
        if not room:
            emit('error', {'message': msg})
            return

        # 验证密码
        if room.get('password') and room['password'] != password:
            emit('error', {'message': '房间密码错误'})
            return

        # 检查房间人数
        online_count = user_service.get_online_count(room['id'])
        if online_count >= room.get('max_members', 100):
            emit('error', {'message': '房间人数已满'})
            return

        # 创建或更新用户
        user, msg = user_service.join_room(
            nickname=nickname,
            room_code=room_code,
            socket_id=request.sid,
            password=password
        )

        if not user:
            emit('error', {'message': msg})
            return

        # 保存房间码到用户信息（用于断开连接时处理）
        user['room_code'] = room_code

        # 加入Socket.IO房间
        join_room(room_code)

        # 获取在线用户列表
        online_users = user_service.get_online_users(room['id'])

        # 获取历史消息
        history_messages = message_service.get_latest_messages(room['id'], limit=50)
        formatted_history = [
            message_service.format_message(msg, user['id']) for msg in history_messages
        ]

        # 发送系统消息
        system_msg, _ = message_service.create_message(
            room_id=room['id'],
            user_id=user['id'],
            content=f'{nickname} 加入了房间',
            msg_type='system'
        )

        # 发送给加入者
        emit('room_joined', format_datetime({
            'room': room,
            'user': user,
            'users': online_users,
            'messages': formatted_history
        }))

        # 通知房间内其他人
        emit('user_joined', format_datetime({
            'user': user,
            'online_count': len(online_users)
        }), room=room_code, include_self=False)

        # 广播系统消息
        if system_msg:
            emit('new_message', format_datetime({
                'message': message_service.format_message(system_msg)
            }), room=room_code)

        logger.info(f'{nickname} 加入房间 {room_code}')

    @socketio.on('leave_room')
    def handle_leave_room(data):
        """处理用户离开房间"""
        room_code = data.get('room_code', '').strip().upper()
        user = user_service.get_user_by_socket_id(request.sid)

        if not user:
            return

        room, _ = room_service.get_room_by_code(room_code)
        if not room:
            return

        # 离开Socket.IO房间
        leave_room(room_code)

        # 设置用户离线
        user_service.set_offline_by_socket(request.sid)

        # 发送系统消息
        system_msg, _ = message_service.create_message(
            room_id=room['id'],
            user_id=user['id'],
            content=f'{user["nickname"]} 离开了房间',
            msg_type='system'
        )

        # 通知房间内其他人
        emit('user_left', format_datetime({
            'user': user,
            'online_count': user_service.get_online_count(room['id'])
        }), room=room_code)

        if system_msg:
            emit('new_message', format_datetime({
                'message': message_service.format_message(system_msg)
            }), room=room_code)

        logger.info(f'{user["nickname"]} 离开房间 {room_code}')

    @socketio.on('send_message')
    def handle_send_message(data):
        """处理发送消息"""
        room_code = data.get('room_code', '').strip().upper()
        content = data.get('content', '').strip()
        msg_type = data.get('msg_type', 'text')
        image_url = data.get('image_url')
        mention_user_id = data.get('mention_user_id')

        user = user_service.get_user_by_socket_id(request.sid)
        if not user:
            emit('error', {'message': '请先加入房间'})
            return

        room, _ = room_service.get_room_by_code(room_code)
        if not room:
            emit('error', {'message': '房间不存在'})
            return

        # 创建消息
        message, msg = message_service.create_message(
            room_id=room['id'],
            user_id=user['id'],
            content=content,
            msg_type=msg_type,
            image_url=image_url,
            mention_user_id=mention_user_id
        )

        if not message:
            emit('error', {'message': msg})
            return

        # 格式化消息
        formatted_message = message_service.format_message(message, user['id'])

        # 广播消息到房间
        emit('new_message', format_datetime({'message': formatted_message}), room=room_code)

        # 如果有@用户，发送专门通知
        if mention_user_id:
            mentioned_user = user_service.get_user_by_id(mention_user_id)
            if mentioned_user and mentioned_user.get('socket_id'):
                emit('mention_notify', format_datetime({
                    'message': formatted_message,
                    'from_user': user
                }), room=mentioned_user['socket_id'])

        logger.info(f'{user["nickname"]} 在 {room_code} 发送消息: {content[:50]}')

    @socketio.on('typing')
    def handle_typing(data):
        """处理正在输入状态"""
        room_code = data.get('room_code', '').strip().upper()
        user = user_service.get_user_by_socket_id(request.sid)

        if user and room_code:
            emit('user_typing', {'user': user}, room=room_code, include_self=False)

    @socketio.on('heartbeat')
    def handle_heartbeat():
        """处理心跳包"""
        user = user_service.get_user_by_socket_id(request.sid)
        if user:
            user_service.update_last_active(user['id'])
