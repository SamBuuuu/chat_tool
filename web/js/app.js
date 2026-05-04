/**
 * 应用主逻辑
 */

const App = {
    // 服务器地址
    serverUrl: window.location.origin,

    // 选中的@用户
    selectedMentionUser: null,

    /**
     * 初始化应用
     */
    init() {
        console.log('应用初始化...');

        // 初始化UI
        UI.init();

        // 绑定事件
        this.bindEvents();

        // 连接服务器
        this.connectServer();

        // 检查URL参数
        this.checkUrlParams();
    },

    /**
     * 绑定事件
     */
    bindEvents() {
        // 加入房间表单
        const joinForm = document.getElementById('join-form');
        if (joinForm) {
            joinForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleJoin();
            });
        }

        // 创建房间按钮
        const createBtn = document.getElementById('btn-create-room');
        if (createBtn) {
            createBtn.addEventListener('click', () => this.handleCreateRoom());
        }

        // 发送消息
        const sendBtn = document.getElementById('btn-send');
        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.handleSendMessage());
        }

        // 消息输入框
        const messageInput = document.getElementById('message-input');
        if (messageInput) {
            // 回车发送
            messageInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.handleSendMessage();
                }
            });

            // 自动调整高度
            messageInput.addEventListener('input', () => {
                this.autoResizeTextarea(messageInput);
                this.handleTyping();
            });
        }

        // 图片上传
        const imageBtn = document.getElementById('btn-image');
        const imageUpload = document.getElementById('image-upload');
        if (imageBtn && imageUpload) {
            imageBtn.addEventListener('click', () => imageUpload.click());
            imageUpload.addEventListener('change', (e) => this.handleImageUpload(e));
        }

        // @用户按钮
        const mentionBtn = document.getElementById('btn-mention');
        if (mentionBtn) {
            mentionBtn.addEventListener('click', () => this.handleMention());
        }
    },

    /**
     * 连接服务器
     */
    connectServer() {
        SocketClient.connect(this.serverUrl);

        // 设置回调
        SocketClient.onRoomJoined = (data) => this.onRoomJoined(data);
        SocketClient.onUserJoined = (data) => this.onUserJoined(data);
        SocketClient.onUserLeft = (data) => this.onUserLeft(data);
        SocketClient.onNewMessage = (data) => this.onNewMessage(data);
        SocketClient.onMentionNotify = (data) => this.onMentionNotify(data);
        SocketClient.onUserTyping = (data) => this.onUserTyping(data);
        SocketClient.onError = (data) => this.onError(data);
    },

    /**
     * 检查URL参数
     */
    checkUrlParams() {
        const roomCode = Utils.getUrlParam('room');
        const nickname = Utils.getUrlParam('nickname');

        if (roomCode) {
            document.getElementById('room-code').value = roomCode;
        }
        if (nickname) {
            document.getElementById('nickname').value = nickname;
        }

        // 如果有房间码，自动显示密码输入框
        if (roomCode) {
            this.checkRoomPassword(roomCode);
        }
    },

    /**
     * 检查房间是否需要密码
     */
    async checkRoomPassword(roomCode) {
        try {
            const response = await fetch(`${this.serverUrl}/api/rooms/${roomCode}`);
            const result = await response.json();

            if (result.code === 0 && result.data && result.data.password) {
                document.getElementById('password-group').style.display = 'block';
            }
        } catch (error) {
            console.error('检查房间密码失败:', error);
        }
    },

    /**
     * 处理加入房间
     */
    handleJoin() {
        const roomCode = document.getElementById('room-code').value.trim().toUpperCase();
        const nickname = document.getElementById('nickname').value.trim();
        const password = document.getElementById('room-password').value;

        if (!roomCode) {
            UI.showError('请输入房间码');
            return;
        }

        if (!nickname) {
            UI.showError('请输入昵称');
            return;
        }

        // 显示登录中状态
        const joinBtn = document.getElementById('btn-join');
        const joinStatus = document.getElementById('join-status');
        joinBtn.disabled = true;
        joinStatus.style.display = 'flex';

        // 保存到本地存储
        Utils.setStorage('last_nickname', nickname);

        // 加入房间
        SocketClient.joinRoom(roomCode, nickname, password);
    },

    /**
     * 处理创建房间
     */
    async handleCreateRoom() {
        const name = document.getElementById('new-room-name').value.trim();
        const type = document.querySelector('input[name="room-type"]:checked').value;
        const password = document.getElementById('new-room-password').value;
        const description = document.getElementById('new-room-description').value.trim();
        const nickname = document.getElementById('creator-nickname').value.trim();

        if (!name) {
            UI.showError('请输入房间名称');
            return;
        }

        if (!nickname) {
            UI.showError('请输入昵称');
            return;
        }

        try {
            const response = await fetch(`${this.serverUrl}/api/rooms`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    name,
                    type,
                    password: password || null,
                    description: description || null,
                    creator_nickname: nickname
                })
            });

            const result = await response.json();

            if (result.code === 0) {
                // 关闭弹窗
                bootstrap.Modal.getInstance(document.getElementById('create-room-modal')).hide();

                // 填充房间码
                document.getElementById('room-code').value = result.data.code;
                document.getElementById('nickname').value = nickname;

                // 如果设置了密码，显示密码输入框
                if (password) {
                    document.getElementById('password-group').style.display = 'block';
                    document.getElementById('room-password').value = password;
                }

                // 自动加入房间
                SocketClient.joinRoom(result.data.code, nickname, password);
            } else {
                UI.showError(result.message || '创建房间失败');
            }
        } catch (error) {
            console.error('创建房间失败:', error);
            UI.showError('创建房间失败，请检查网络连接');
        }
    },

    /**
     * 处理发送消息
     */
    handleSendMessage() {
        const input = document.getElementById('message-input');
        const content = input.value.trim();

        if (!content) return;

        // 检查是否有@用户
        let mentionUserId = null;
        if (this.selectedMentionUser) {
            mentionUserId = this.selectedMentionUser.id;
            this.selectedMentionUser = null;
        }

        // 增加待发送消息计数
        this.pendingMessages = (this.pendingMessages || 0) + 1;
        UI.showInputStatus('发送中...');
        
        SocketClient.sendMessage(content, 'text', null, mentionUserId);
        UI.clearInput();
    },

    /**
     * 处理图片上传
     */
    async handleImageUpload(event) {
        const file = event.target.files[0];
        if (!file) return;

        // 验证文件大小
        if (file.size > 5 * 1024 * 1024) {
            UI.showError('图片大小不能超过5MB');
            return;
        }

        // 验证文件类型
        const allowedTypes = ['image/jpeg', 'image/png', 'image/gif'];
        if (!allowedTypes.includes(file.type)) {
            UI.showError('仅支持 JPG、PNG、GIF 格式的图片');
            return;
        }

        try {
            // 上传图片
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch(`${this.serverUrl}/api/upload/image`, {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.code === 0) {
                // 发送图片消息
                SocketClient.sendMessage('图片', 'image', result.data.url);
            } else {
                UI.showError(result.message || '上传失败');
            }
        } catch (error) {
            console.error('上传图片失败:', error);
            UI.showError('上传图片失败');
        }

        // 清空文件输入
        event.target.value = '';
    },

    /**
     * 处理@用户
     */
    handleMention() {
        UI.showMentionModal((userId, nickname) => {
            const input = document.getElementById('message-input');
            input.value += `@${nickname} `;
            input.focus();
            this.selectedMentionUser = { id: userId, nickname };
        });
    },

    /**
     * 处理输入状态
     */
    handleTyping: Utils.debounce(function () {
        SocketClient.sendTyping();
    }, 500),

    /**
     * 自动调整文本框高度
     */
    autoResizeTextarea(textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 100) + 'px';
    },

    /**
     * 离开房间
     */
    leaveRoom() {
        SocketClient.leaveRoom();
        UI.switchPage('join-page');
    },

    // ========== Socket.IO 回调 ==========

    /**
     * 加入房间成功
     */
    onRoomJoined(data) {
        // 隐藏登录状态
        const joinBtn = document.getElementById('btn-join');
        const joinStatus = document.getElementById('join-status');
        if (joinBtn) joinBtn.disabled = false;
        if (joinStatus) joinStatus.style.display = 'none';
        
        UI.switchPage('chat-page');
        UI.updateRoomInfo(data.room);
        UI.updateUserList(data.users);
        UI.loadMessages(data.messages);
        UI.currentUser = data.user;
        UI.updateCurrentUser(data.user);

        // 保存房间信息
        Utils.setStorage('current_room', {
            code: data.room.code,
            name: data.room.name
        });
    },

    /**
     * 新用户加入
     */
    onUserJoined(data) {
        UI.addUserToList(data.user);
        UI.showNotification('新用户加入', `${data.user.nickname} 加入了房间`);
    },

    /**
     * 用户离开
     */
    onUserLeft(data) {
        UI.removeUserFromList(data.user);
    },

    /**
     * 新消息
     */
    onNewMessage(data) {
        UI.appendMessage(data.message);
        
        // 显示浏览器通知
        UI.showMessageNotification(data.message);

        // 播放提示音
        if (data.message.user_id !== SocketClient.currentUser?.id) {
            this.playNotificationSound();
        } else {
            // 收到自己发送的消息，减少待发送计数
            this.pendingMessages = Math.max(0, (this.pendingMessages || 0) - 1);
            if (this.pendingMessages === 0) {
                UI.hideInputStatus();
            }
        }
    },

    /**
     * 被@通知
     */
    onMentionNotify(data) {
        UI.showMentionNotification(data);
        this.playMentionSound();
    },

    /**
     * 用户正在输入
     */
    onUserTyping(data) {
        UI.showTypingIndicator(data.user);
    },

    /**
     * 错误处理
     */
    onError(data) {
        // 隐藏登录状态
        const joinBtn = document.getElementById('btn-join');
        const joinStatus = document.getElementById('join-status');
        if (joinBtn) joinBtn.disabled = false;
        if (joinStatus) joinStatus.style.display = 'none';
        
        UI.showError(data.message);
    },

    /**
     * 播放消息提示音
     */
    playNotificationSound() {
        // 检查是否启用通知
        const enabled = Utils.getStorage('notification_enabled');
        if (enabled === false) return;

        try {
            const audio = new Audio('/assets/sounds/message.mp3');
            audio.volume = 0.3;
            audio.play().catch(() => {});
        } catch (e) {
            // 忽略音频播放失败
        }
    },

    /**
     * 播放@提示音
     */
    playMentionSound() {
        try {
            const audio = new Audio('/assets/sounds/mention.mp3');
            audio.volume = 0.5;
            audio.play().catch(() => {});
        } catch (e) {
            // 忽略音频播放失败
        }
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
