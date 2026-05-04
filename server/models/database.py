import pymysql
from contextlib import contextmanager
from config import Config


def get_connection():
    """获取数据库连接"""
    return pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        charset=Config.MYSQL_CHARSET,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )


@contextmanager
def get_db_cursor():
    """获取数据库游标的上下文管理器"""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            yield cursor
    except Exception as e:
        raise e
    finally:
        conn.close()


def init_db():
    """初始化数据库表结构"""
    conn = pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        charset=Config.MYSQL_CHARSET
    )

    try:
        with conn.cursor() as cursor:
            # 创建数据库
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DATABASE}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cursor.execute(f"USE `{Config.MYSQL_DATABASE}`")

            # 创建房间表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `rooms` (
                    `id` INT PRIMARY KEY AUTO_INCREMENT,
                    `code` VARCHAR(20) UNIQUE NOT NULL COMMENT '房间码',
                    `name` VARCHAR(100) NOT NULL COMMENT '房间名称',
                    `type` ENUM('permanent', 'temporary') NOT NULL COMMENT '房间类型',
                    `password` VARCHAR(100) DEFAULT NULL COMMENT '房间密码',
                    `creator_nickname` VARCHAR(50) NOT NULL COMMENT '创建者昵称',
                    `max_members` INT DEFAULT 100 COMMENT '最大成员数',
                    `description` TEXT DEFAULT NULL COMMENT '房间描述',
                    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
                    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    `deleted_at` DATETIME DEFAULT NULL COMMENT '软删除时间',
                    INDEX `idx_code` (`code`),
                    INDEX `idx_type` (`type`),
                    INDEX `idx_deleted_at` (`deleted_at`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='房间表'
            """)

            # 创建用户表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `users` (
                    `id` INT PRIMARY KEY AUTO_INCREMENT,
                    `nickname` VARCHAR(50) NOT NULL COMMENT '用户昵称',
                    `room_id` INT NOT NULL COMMENT '房间ID',
                    `socket_id` VARCHAR(100) DEFAULT NULL COMMENT 'Socket.IO连接ID',
                    `is_online` TINYINT(1) DEFAULT 1 COMMENT '是否在线',
                    `last_active_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '最后活跃时间',
                    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
                    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX `idx_room_id` (`room_id`),
                    INDEX `idx_socket_id` (`socket_id`),
                    INDEX `idx_is_online` (`is_online`),
                    UNIQUE KEY `uk_nickname_room` (`nickname`, `room_id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表'
            """)

            # 创建消息表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `messages` (
                    `id` INT PRIMARY KEY AUTO_INCREMENT,
                    `room_id` INT NOT NULL COMMENT '房间ID',
                    `user_id` INT NOT NULL COMMENT '发送者ID',
                    `content` TEXT NOT NULL COMMENT '消息内容',
                    `msg_type` ENUM('text', 'image', 'system') NOT NULL DEFAULT 'text' COMMENT '消息类型',
                    `image_url` VARCHAR(500) DEFAULT NULL COMMENT '图片URL',
                    `mention_user_id` INT DEFAULT NULL COMMENT '被@的用户ID',
                    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
                    INDEX `idx_room_id` (`room_id`),
                    INDEX `idx_user_id` (`user_id`),
                    INDEX `idx_created_at` (`created_at`),
                    INDEX `idx_msg_type` (`msg_type`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息表'
            """)

            # 创建默认固定房间 inspur
            cursor.execute("""
                INSERT IGNORE INTO `rooms` (`code`, `name`, `type`, `creator_nickname`, `description`)
                VALUES ('INSPUR', '浪潮聊天室', 'permanent', 'system', '浪潮长期固定房间')
            """)

        print("数据库初始化成功")
    except Exception as e:
        print(f"数据库初始化失败: {e}")
        raise e
    finally:
        conn.close()
