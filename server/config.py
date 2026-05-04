import os

# 获取项目根目录（chat_tool目录）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Config:
    """应用配置"""

    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY', 'chat-tool-secret-key-2024')
    DEBUG = os.environ.get('DEBUG', 'true').lower() == 'true'

    # 服务配置
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))

    # 数据库配置
    MYSQL_HOST = os.environ.get('MYSQL_HOST', '100.64.1.2')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'Buxiangtong1.')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'chat_tool')
    MYSQL_CHARSET = 'utf8mb4'

    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'server', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    # 房间配置
    MAX_ROOM_MEMBERS = 100
    ROOM_CODE_LENGTH = 6

    # 消息配置
    MESSAGE_PAGE_SIZE = 50

    # 静态文件配置
    STATIC_FOLDER = os.path.join(BASE_DIR, 'web')

    @staticmethod
    def init_app(app):
        """初始化应用配置"""
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
