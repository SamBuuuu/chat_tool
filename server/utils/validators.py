import re
from config import Config


def validate_room_name(name):
    """验证房间名称"""
    if not name or not name.strip():
        return False, '房间名称不能为空'
    if len(name) > 100:
        return False, '房间名称不能超过100个字符'
    return True, ''


def validate_nickname(nickname):
    """验证昵称"""
    if not nickname or not nickname.strip():
        return False, '昵称不能为空'
    if len(nickname) > 50:
        return False, '昵称不能超过50个字符'
    if len(nickname) < 2:
        return False, '昵称不能少于2个字符'
    # 只允许字母、数字、中文、下划线
    if not re.match(r'^[\w\u4e00-\u9fa5]+$', nickname):
        return False, '昵称只能包含字母、数字、中文和下划线'
    return True, ''


def validate_room_type(room_type):
    """验证房间类型"""
    if room_type not in ('permanent', 'temporary'):
        return False, '房间类型无效，必须是 permanent 或 temporary'
    return True, ''


def validate_password(password):
    """验证密码"""
    if password and len(password) > 100:
        return False, '密码不能超过100个字符'
    return True, ''


def validate_message_content(content):
    """验证消息内容"""
    if not content or not content.strip():
        return False, '消息内容不能为空'
    if len(content) > 5000:
        return False, '消息内容不能超过5000个字符'
    return True, ''


def allowed_file(filename):
    """检查文件是否允许上传"""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def validate_image_file(file):
    """验证图片文件"""
    if not file:
        return False, '请选择文件'
    if not allowed_file(file.filename):
        return False, '不支持的文件格式，仅支持: png, jpg, jpeg, gif'
    return True, ''
