/**
 * Socket.IO客户端封装
 */

const SocketClient = {
    socket: null,
    roomCode: null,
    nickname: null,
    currentUser: null,
    connected: false,

    // 回调函数
    onRoomJoined: null,
    onUserJoined: null,
    onUserLeft: null,
    onNewMessage: null,
    onMentionNotify: null,
    onUserTyping: null,
    onError: null,

    /**
     * 连接服务器
     */
    connect(serverUrl) {
        console.log('正在连接服务器...', serverUrl);

        this.socket = io(serverUrl, {
            transports: ['websocket', 'polling'],
            reconnection: true,
            reconnectionAttempts: 5,
            reconnectionDelay: 1000
        });

        this.setupEventListeners();
    },

    /**
     * 设置事件监听
     */
    setupEventListeners() {
        // 连接成功
        this.socket.on('connect', () => {
            console.log('已连接到服务器');
            this.connected = true;
            this.startHeartbeat();

            // 如果之前在房间中，重新加入
            if (this.roomCode && this.nickname) {
                this.joinRoom(this.roomCode, this.nickname);
            }
        });

        // 连接断开
        this.socket.on('disconnect', (reason) => {
            console.log('与服务器断开连接:', reason);
            this.connected = false;
            this.stopHeartbeat();
        });

        // 重连尝试
        this.socket.on('reconnect_attempt', (attempt) => {
            console.log(`尝试重新连接 (${attempt})...`);
        });

        // 重连成功
        this.socket.on('reconnect', () => {
            console.log('重新连接成功');
        });

        // 加入房间成功
        this.socket.on('room_joined', (data) => {
            console.log('成功加入房间:', data);
            this.currentUser = data.user;
            this.roomCode = data.room.code;

            if (this.onRoomJoined) {
                this.onRoomJoined(data);
            }
        });

        // 新用户加入
        this.socket.on('user_joined', (data) => {
            console.log('新用户加入:', data);
            if (this.onUserJoined) {
                this.onUserJoined(data);
            }
        });

        // 用户离开
        this.socket.on('user_left', (data) => {
            console.log('用户离开:', data);
            if (this.onUserLeft) {
                this.onUserLeft(data);
            }
        });

        // 新消息
        this.socket.on('new_message', (data) => {
            if (this.onNewMessage) {
                this.onNewMessage(data);
            }
        });

        // 被@通知
        this.socket.on('mention_notify', (data) => {
            console.log('收到@通知:', data);
            if (this.onMentionNotify) {
                this.onMentionNotify(data);
            }
        });

        // 用户正在输入
        this.socket.on('user_typing', (data) => {
            if (this.onUserTyping) {
                this.onUserTyping(data);
            }
        });

        // 错误处理
        this.socket.on('error', (data) => {
            console.error('服务器错误:', data);
            if (this.onError) {
                this.onError(data);
            }
        });
    },

    /**
     * 加入房间
     */
    joinRoom(roomCode, nickname, password = '') {
        this.roomCode = roomCode.toUpperCase();
        this.nickname = nickname;

        this.socket.emit('join_room', {
            room_code: this.roomCode,
            nickname: nickname,
            password: password
        });
    },

    /**
     * 离开房间
     */
    leaveRoom() {
        if (this.roomCode) {
            this.socket.emit('leave_room', {
                room_code: this.roomCode
            });
            this.roomCode = null;
            this.currentUser = null;
        }
    },

    /**
     * 发送消息
     */
    sendMessage(content, msgType = 'text', imageUrl = null, mentionUserId = null) {
        if (!this.roomCode) {
            console.error('未加入房间');
            return;
        }

        this.socket.emit('send_message', {
            room_code: this.roomCode,
            content: content,
            msg_type: msgType,
            image_url: imageUrl,
            mention_user_id: mentionUserId
        });
    },

    /**
     * 发送正在输入状态
     */
    sendTyping() {
        if (this.roomCode) {
            this.socket.emit('typing', {
                room_code: this.roomCode
            });
        }
    },

    /**
     * 发送心跳包
     */
    sendHeartbeat() {
        if (this.socket && this.connected) {
            this.socket.emit('heartbeat');
        }
    },

    /**
     * 启动心跳
     */
    startHeartbeat() {
        // 每10分钟发送一次心跳
        this.heartbeatInterval = setInterval(() => {
            this.sendHeartbeat();
        }, 600000);
    },

    /**
     * 停止心跳
     */
    stopHeartbeat() {
        if (this.heartbeatInterval) {
            clearInterval(this.heartbeatInterval);
            this.heartbeatInterval = null;
        }
    },

    /**
     * 断开连接
     */
    disconnect() {
        this.stopHeartbeat();
        if (this.socket) {
            this.socket.disconnect();
        }
    },

    /**
     * 是否已连接
     */
    isConnected() {
        return this.connected && this.socket && this.socket.connected;
    }
};
