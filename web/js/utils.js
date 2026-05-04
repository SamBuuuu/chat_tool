/**
 * 工具函数
 */

const Utils = {
    /**
     * 格式化时间
     */
    formatTime(dateStr) {
        if (!dateStr) return '';
        const date = new Date(dateStr);
        const now = new Date();
        const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
        const messageDate = new Date(date.getFullYear(), date.getMonth(), date.getDate());

        const timeStr = date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });

        if (messageDate.getTime() === today.getTime()) {
            return timeStr;
        }

        const yesterday = new Date(today);
        yesterday.setDate(yesterday.getDate() - 1);

        if (messageDate.getTime() === yesterday.getTime()) {
            return `昨天 ${timeStr}`;
        }

        return date.toLocaleDateString('zh-CN', {
            month: '2-digit',
            day: '2-digit'
        }) + ' ' + timeStr;
    },

    /**
     * HTML转义
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },

    /**
     * 处理消息中的@标记
     */
    processMentions(content, users) {
        let processed = Utils.escapeHtml(content);

        // 匹配 @昵称 格式
        const mentionRegex = /@(\S+)\s/g;
        let match;
        while ((match = mentionRegex.exec(content)) !== null) {
            const mentionName = match[1];
            const user = users.find(u => u.nickname === mentionName);
            if (user) {
                processed = processed.replace(
                    `@${Utils.escapeHtml(mentionName)}`,
                    `<span class="mention" data-user-id="${user.id}">@${Utils.escapeHtml(mentionName)}</span>`
                );
            }
        }

        return processed;
    },

    /**
     * 生成用户头像首字母
     */
    getAvatarLetter(nickname) {
        if (!nickname) return '?';
        // 如果是中文，取第一个字
        if (/[\u4e00-\u9fa5]/.test(nickname)) {
            return nickname.charAt(0);
        }
        // 否则取首字母大写
        return nickname.charAt(0).toUpperCase();
    },

    /**
     * 防抖函数
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * 生成随机ID
     */
    generateId() {
        return Math.random().toString(36).substr(2, 9);
    },

    /**
     * 检查是否为图片消息
     */
    isImageMessage(message) {
        return message.msg_type === 'image' && message.image_url;
    },

    /**
     * 检查是否为系统消息
     */
    isSystemMessage(message) {
        return message.msg_type === 'system';
    },

    /**
     * 获取URL参数
     */
    getUrlParam(name) {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get(name);
    },

    /**
     * 设置本地存储
     */
    setStorage(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.error('设置本地存储失败:', e);
        }
    },

    /**
     * 获取本地存储
     */
    getStorage(key) {
        try {
            const value = localStorage.getItem(key);
            return value ? JSON.parse(value) : null;
        } catch (e) {
            console.error('获取本地存储失败:', e);
            return null;
        }
    },

    /**
     * 删除本地存储
     */
    removeStorage(key) {
        try {
            localStorage.removeItem(key);
        } catch (e) {
            console.error('删除本地存储失败:', e);
        }
    }
};
