import argparse
import os
import sys

# 确保server目录在Python路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, send_from_directory, request
from flask_socketio import SocketIO
from flask_cors import CORS
from config import Config, BASE_DIR
from utils.logger import setup_logger

# 创建Flask应用
app = Flask(__name__, static_folder=os.path.join(BASE_DIR, 'web'), static_url_path='')
app.config.from_object(Config)

# 配置日志
logger = setup_logger(app)

# 跨域支持
CORS(app)

# Socket.IO 初始化
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# 注册蓝图
from api.room import room_bp
from api.user import user_bp
from api.message import message_bp
from api.upload import upload_bp

app.register_blueprint(room_bp, url_prefix='/api')
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(message_bp, url_prefix='/api')
app.register_blueprint(upload_bp, url_prefix='/api')

# 注册Socket.IO事件
from socket_handlers.events import register_events
register_events(socketio)


# 静态文件服务
@app.route('/')
def index():
    """首页"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/static/uploads/<path:filename>')
def uploaded_file(filename):
    """上传文件访问"""
    return send_from_directory(Config.UPLOAD_FOLDER, filename)


# 错误处理
@app.errorhandler(404)
def not_found(e):
    """404错误"""
    logger.warning(f'404 Not Found: {request.url}')
    return {'code': 404, 'message': '资源不存在'}, 404


@app.errorhandler(500)
def internal_error(e):
    """500错误"""
    logger.error(f'500 Internal Server Error: {str(e)}', exc_info=True)
    return {'code': 500, 'message': '服务器内部错误'}, 500


def init_app():
    """初始化应用"""
    # 初始化配置
    Config.init_app(app)

    # 初始化数据库
    from models.database import init_db
    init_db()

    logger.info("=" * 50)
    logger.info("多端实时聊天室服务端启动中...")
    logger.info(f"服务地址: http://{Config.HOST}:{Config.PORT}")
    logger.info("=" * 50)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='多端实时聊天室服务端')
    parser.add_argument('--host', default=Config.HOST, help='监听地址')
    parser.add_argument('--port', type=int, default=Config.PORT, help='监听端口')
    parser.add_argument('--debug', action='store_true', default=Config.DEBUG, help='调试模式')

    args = parser.parse_args()

    # 初始化应用
    init_app()

    # 启动服务
    socketio.run(
        app,
        host=args.host,
        port=args.port,
        debug=args.debug,
        allow_unsafe_werkzeug=True
    )


if __name__ == '__main__':
    main()
