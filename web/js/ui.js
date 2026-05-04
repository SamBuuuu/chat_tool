/**
 * UI操作封装
 */

const UI = {
    // 当前房间信息
    currentRoom: null,
    currentUser: null,
    onlineUsers: [],

    /**
     * 初始化UI
     */
    init() {
        this.bindEvents();
        this.checkNotificationPermission();
    },

    /**
     * 绑定基础事件
     */
    bindEvents() {
        // 侧边栏切换（移动端）
        const toggleBtn = document.getElementById('toggle-sidebar');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', () => this.toggleSidebar());
        }

        // 通知开关
        const notifBtn = document.getElementById('toggle-notification');
        if (notifBtn) {
            notifBtn.addEventListener('click', () => this.toggleNotification());
        }

        // 离开房间
        const leaveBtn = document.getElementById('leave-room');
        if (leaveBtn) {
            leaveBtn.addEventListener('click', () => {
                if (confirm('确定要离开房间吗？')) {
                    App.leaveRoom();
                }
            });
        }
    },

    /**
     * 切换页面
     */
    switchPage(pageId) {
        document.querySelectorAll('.page').forEach(page => {
            page.classList.remove('active');
        });
        document.getElementById(pageId).classList.add('active');
    },

    /**
     * 更新房间信息
     */
    updateRoomInfo(room) {
        this.currentRoom = room;
        document.getElementById('room-name').textContent = room.name;
        document.getElementById('current-room-code').textContent = room.code;
    },

    /**
     * 更新当前用户信息
     */
    updateCurrentUser(user) {
        this.currentUser = user;
        document.getElementById('current-user-name').textContent = user.nickname;
    },

    /**
     * 更新用户列表
     */
    updateUserList(users) {
        this.onlineUsers = users;
        const container = document.getElementById('user-list');
        const countEl = document.getElementById('online-count');

        countEl.textContent = users.length;

        container.innerHTML = users.map(user => `
            <div class="user-item online" data-user-id="${user.id}">
                <span class="status-dot"></span>
                <span class="nickname">${Utils.escapeHtml(user.nickname)}</span>
            </div>
        `).join('');
    },

    /**
     * 添加用户到列表
     */
    addUserToList(user) {
        const container = document.getElementById('user-list');
        const existing = container.querySelector(`[data-user-id="${user.id}"]`);

        if (existing) {
            existing.classList.remove('offline');
            existing.classList.add('online');
            return;
        }

        const html = `
            <div class="user-item online" data-user-id="${user.id}">
                <span class="status-dot"></span>
                <span class="nickname">${Utils.escapeHtml(user.nickname)}</span>
            </div>
        `;
        container.insertAdjacentHTML('beforeend', html);

        // 更新在线人数
        this.updateOnlineCount(1);
    },

    /**
     * 从列表移除用户
     */
    removeUserFromList(user) {
        const element = document.querySelector(`[data-user-id="${user.id}"]`);
        if (element) {
            element.classList.remove('online');
            element.classList.add('offline');

            // 3秒后移除
            setTimeout(() => {
                element.remove();
                this.updateOnlineCount(-1);
            }, 3000);
        }
    },

    /**
     * 更新在线人数
     */
    updateOnlineCount(change) {
        const countEl = document.getElementById('online-count');
        let count = parseInt(countEl.textContent) || 0;
        count = Math.max(0, count + change);
        countEl.textContent = count;
    },

    /**
     * 加载历史消息
     */
    loadMessages(messages) {
        const container = document.getElementById('message-list');
        container.innerHTML = '';

        if (messages && messages.length > 0) {
            messages.forEach(message => {
                this.appendMessage(message, false);
            });
            this.scrollToBottom();
        }
    },

    /**
     * 追加消息
     */
    appendMessage(message, scroll = true) {
        const container = document.getElementById('message-list');
        let html = '';
        const isMine = this.currentUser && message.user_id === this.currentUser.id;

        if (Utils.isSystemMessage(message)) {
            html = `
                <div class="message system-message" data-message-id="${message.id}">
                    <div class="content-wrapper">
                        <span class="content">${Utils.escapeHtml(message.content)}</span>
                    </div>
                </div>
            `;
        } else if (Utils.isImageMessage(message)) {
            html = `
                <div class="message ${isMine ? 'mine' : 'other'}" data-message-id="${message.id}">
                    <span class="nickname">${Utils.escapeHtml(message.nickname)}</span>
                    <div class="content-wrapper">
                        <div class="image-container">
                            <img src="${message.image_url}" alt="图片" 
                                 onclick="UI.previewImage('${message.image_url}')"
                                 loading="lazy" />
                        </div>
                    </div>
                    <span class="time">${Utils.formatTime(message.created_at)}</span>
                </div>
            `;
        } else {
            const processedContent = Utils.processMentions(message.content, this.onlineUsers);
            html = `
                <div class="message ${isMine ? 'mine' : 'other'}" data-message-id="${message.id}">
                    <span class="nickname">${Utils.escapeHtml(message.nickname)}</span>
                    <div class="content-wrapper">
                        <span class="content">${processedContent}</span>
                    </div>
                    <span class="time">${Utils.formatTime(message.created_at)}</span>
                </div>
            `;
        }

        container.insertAdjacentHTML('beforeend', html);

        if (scroll) {
            this.scrollToBottom();
        }
    },

    /**
     * 滚动到底部
     */
    scrollToBottom() {
        const container = document.getElementById('message-list');
        container.scrollTop = container.scrollHeight;
    },

    /**
     * 显示通知
     */
    showNotification(title, body) {
        // 检查通知权限
        if (Notification.permission !== 'granted') {
            return;
        }

        const notification = new Notification(title, {
            body: body,
            icon: '/assets/icon.png',
            tag: 'chat-notification'
        });

        notification.onclick = () => {
            window.focus();
            notification.close();
        };

        // 5秒后自动关闭
        setTimeout(() => notification.close(), 5000);
    },

    /**
     * 显示新消息通知
     */
    showMessageNotification(message) {
        // 检查是否启用通知
        const enabled = Utils.getStorage('notification_enabled');
        if (enabled === false) return;
        
        // 不通知自己的消息
        if (this.currentUser && message.user_id === this.currentUser.id) return;
        
        // 不通知系统消息
        if (Utils.isSystemMessage(message)) return;

        this.showNotification(
            `${message.nickname}`,
            message.content || '[图片]'
        );
    },

    /**
     * 显示@通知
     */
    showMentionNotification(data) {
        this.showNotification(
            `${data.from_user.nickname} @了你`,
            data.message.content
        );
    },

    /**
     * 显示输入状态
     */
    showTypingIndicator(user) {
        const indicator = document.getElementById('typing-indicator');
        const textEl = indicator.querySelector('.typing-text');

        textEl.textContent = `${user.nickname} 正在输入...`;
        indicator.style.display = 'flex';

        clearTimeout(this.typingTimeout);
        this.typingTimeout = setTimeout(() => {
            indicator.style.display = 'none';
        }, 2000);
    },

    /**
     * 显示错误
     */
    showError(message) {
        alert(message);
    },

    /**
     * 图片预览
     */
    previewImage(url) {
        const previewImg = document.getElementById('preview-image');
        previewImg.src = url;

        const modal = new bootstrap.Modal(document.getElementById('image-preview-modal'));
        modal.show();
    },

    /**
     * 切换侧边栏
     */
    toggleSidebar() {
        const sidebar = document.getElementById('chat-sidebar');
        sidebar.classList.toggle('show');

        // 创建/移除遮罩层
        let overlay = document.querySelector('.sidebar-overlay');
        if (!overlay) {
            overlay = document.createElement('div');
            overlay.className = 'sidebar-overlay';
            overlay.addEventListener('click', () => this.toggleSidebar());
            document.body.appendChild(overlay);
        }
        overlay.classList.toggle('show');
    },

    /**
     * 切换通知
     */
    toggleNotification() {
        if (Notification.permission === 'granted') {
            // 已有权限，切换存储的设置
            const enabled = Utils.getStorage('notification_enabled');
            Utils.setStorage('notification_enabled', !enabled);
            this.updateNotificationIcon(!enabled);
        } else if (Notification.permission !== 'denied') {
            // 请求权限
            Notification.requestPermission().then(permission => {
                if (permission === 'granted') {
                    Utils.setStorage('notification_enabled', true);
                    this.updateNotificationIcon(true);
                    this.showNotification('通知已开启', '您将收到新消息通知');
                }
            });
        }
    },

    /**
     * 检查通知权限
     */
    checkNotificationPermission() {
        const enabled = Utils.getStorage('notification_enabled');
        this.updateNotificationIcon(enabled !== false && Notification.permission === 'granted');
    },

    /**
     * 更新通知图标
     */
    updateNotificationIcon(enabled) {
        const btn = document.getElementById('toggle-notification');
        if (btn) {
            btn.innerHTML = enabled
                ? '<i class="bi bi-bell-fill"></i>'
                : '<i class="bi bi-bell-slash"></i>';
        }
    },

    /**
     * 显示@用户弹窗
     */
    showMentionModal(callback) {
        const container = document.getElementById('mention-user-list');
        const otherUsers = this.onlineUsers.filter(u => u.id !== this.currentUser?.id);

        container.innerHTML = otherUsers.map(user => `
            <div class="mention-user-item" data-user-id="${user.id}" data-nickname="${Utils.escapeHtml(user.nickname)}">
                <div class="avatar">${Utils.getAvatarLetter(user.nickname)}</div>
                <span>${Utils.escapeHtml(user.nickname)}</span>
            </div>
        `).join('');

        // 绑定点击事件
        container.querySelectorAll('.mention-user-item').forEach(item => {
            item.addEventListener('click', () => {
                const userId = parseInt(item.dataset.userId);
                const nickname = item.dataset.nickname;
                callback(userId, nickname);
                bootstrap.Modal.getInstance(document.getElementById('mention-modal')).hide();
            });
        });

        const modal = new bootstrap.Modal(document.getElementById('mention-modal'));
        modal.show();
    },

    /**
     * 清空输入框
     */
    clearInput() {
        const input = document.getElementById('message-input');
        input.value = '';
        input.style.height = 'auto';
        input.focus();
    },

    /**
     * 显示输入状态
     */
    showInputStatus(text) {
        const statusEl = document.getElementById('input-status');
        const textEl = statusEl.querySelector('.status-text');
        textEl.textContent = text;
        statusEl.style.display = 'inline-flex';
    },

    /**
     * 隐藏输入状态
     */
    hideInputStatus() {
        const statusEl = document.getElementById('input-status');
        statusEl.style.display = 'none';
    }
};
