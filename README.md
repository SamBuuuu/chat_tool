# 多端实时聊天室

一个支持Web端、微信小程序和Linux命令行的实时聊天室系统。

## 功能特性

- 多端支持：Web浏览器、微信小程序、Linux命令行
- 实时通信：基于Socket.IO协议，支持WebSocket和HTTP长轮询
- 房间管理：支持固定房间和临时房间
- 消息类型：文字消息、图片消息、系统消息
- @功能：支持@房间内其他用户
- 浏览器通知：新消息桌面通知
- 历史消息：支持查看历史聊天记录

## 快速开始

### 环境要求

- Python 3.9+
- MySQL 5.7.44

### 安装步骤

1. 克隆项目
```bash
git clone <repository-url>
cd chat_tool
```

2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库等信息
```

3. 启动服务

**Windows:**
```bash
start.bat
```

**Linux:**
```bash
chmod +x start.sh
./start.sh
```

4. 访问应用

打开浏览器访问 http://localhost:5000

### Docker部署

```bash
cd docker
docker-compose up -d
```

## 项目结构

```
chat_tool/
├── server/              # 服务端
│   ├── app.py          # 应用入口
│   ├── config.py       # 配置文件
│   ├── models/         # 数据模型
│   ├── api/            # RESTful API
│   ├── socketio/       # Socket.IO事件
│   ├── services/       # 业务逻辑
│   └── utils/          # 工具函数
├── web/                 # Web前端
│   ├── index.html      # 主页面
│   ├── css/            # 样式文件
│   └── js/             # JavaScript
├── cli/                 # Linux命令行客户端
├── miniprogram/        # 微信小程序
├── docker/             # Docker配置
└── docs/               # 文档
```

## API文档

### RESTful API

- `POST /api/rooms` - 创建房间
- `GET /api/rooms/{code}` - 获取房间信息
- `POST /api/rooms/{code}/verify` - 验证房间密码
- `DELETE /api/rooms/{code}` - 删除房间
- `GET /api/rooms/{code}/users` - 获取在线用户
- `GET /api/rooms/{code}/messages` - 获取历史消息
- `POST /api/upload/image` - 上传图片

### Socket.IO事件

**客户端 → 服务端:**
- `join_room` - 加入房间
- `leave_room` - 离开房间
- `send_message` - 发送消息
- `typing` - 正在输入

**服务端 → 客户端:**
- `room_joined` - 成功加入房间
- `user_joined` - 新用户加入
- `user_left` - 用户离开
- `new_message` - 新消息
- `mention_notify` - 被@通知
- `user_typing` - 用户正在输入
- `error` - 错误通知

## 许可证

MIT License
