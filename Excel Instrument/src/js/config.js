// 统一的API配置文件
const CONFIG = {
    // API基础路径（相对路径，便于部署）
    API_BASE: '',
    
    // 服务器地址（自动获取当前域名和端口）
    SERVER_URL: window.location.origin,
    
    // API端点
    ENDPOINTS: {
        ADD_WATERMARK: '/add-watermark',
        INSERT_WATERMARK: '/insert-watermark',
        CONVERT_TO_WORD: '/convert-to-word',
        URL_TO_IMAGE: '/url-to-image',
        GENERATE_FROM_TEMPLATE: '/generate-from-template',
        HEALTH: '/health',
        INFO: '/info'
    },
    
    // 请求超时时间（毫秒）
    TIMEOUT: 30000,
    
    // 最大文件大小（字节）
    MAX_FILE_SIZE: 100 * 1024 * 1024, // 100MB
    
    // 支持的文件类型
    SUPPORTED_FILE_TYPES: [
        '.xlsx',
        '.xls',
        '.xlsm',
        '.csv'
    ],
    
    // 是否启用调试模式
    DEBUG: true
};

// 如果不在服务器环境，使用本地开发配置
if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    CONFIG.API_BASE = 'http://localhost:8765';
}

// 统一错误处理
const ErrorHandler = {
    /**
     * 处理API错误
     * @param {Error} error - 错误对象
     * @param {string} context - 错误上下文
     * @returns {string} 错误消息
     */
    handleApiError(error, context = '') {
        console.error(`${context} 错误:`, error);

        let errorMessage = '操作失败，请重试';

        if (error.response) {
            const status = error.response.status;
            switch (status) {
                case 400:
                    errorMessage = '请求参数错误，请检查输入';
                    break;
                case 401:
                    errorMessage = '未授权，请登录后重试';
                    break;
                case 403:
                    errorMessage = '无权限执行此操作';
                    break;
                case 404:
                    errorMessage = '请求的资源不存在，请确认服务器运行中';
                    break;
                case 413:
                    errorMessage = '文件过大，请选择小于100MB的文件';
                    break;
                case 500:
                    errorMessage = '服务器内部错误，请联系管理员';
                    break;
                default:
                    errorMessage = `请求失败 (${status})`;
            }
        } else if (error.message) {
            if (error.message.includes('Failed to fetch')) {
                errorMessage = '网络错误：服务器未响应或无法连接';
            } else {
                errorMessage = error.message;
            }
        }

        // 显示通知
        Notification.show(errorMessage, 'error');

        return errorMessage;
    }
};

// 通知系统
const Notification = {
    /**
     * 显示通知
     * @param {string} message - 通知消息
     * @param {string} type - 通知类型: 'success', 'error', 'warning', 'info'
     * @param {number} duration - 持续时间（毫秒）
     */
    show(message, type = 'info', duration = 3000) {
        // 移除现有通知
        const existing = document.querySelectorAll('.notification');
        existing.forEach(n => n.remove());

        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <span class="notification-icon">${this.getIcon(type)}</span>
            <span class="notification-message">${message}</span>
            <button class="notification-close">×</button>
        `;

        // 添加样式（如果还未添加）
        if (!document.querySelector('#notification-styles')) {
            this.addStyles();
        }

        // 添加到页面
        document.body.appendChild(notification);

        // 添加关闭事件
        notification.querySelector('.notification-close').addEventListener('click', () => {
            this.close(notification);
        });

        // 自动移除
        if (duration > 0) {
            setTimeout(() => this.close(notification), duration);
        }
    },

    /**
     * 关闭通知
     * @param {HTMLElement} notification - 通知元素
     */
    close(notification) {
        notification.classList.add('notification-hide');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    },

    /**
     * 获取通知图标
     */
    getIcon(type) {
        const icons = {
            success: '✓',
            error: '✕',
            warning: '⚠',
            info: 'ℹ'
        };
        return icons[type] || 'ℹ';
    },

    /**
     * 添加通知样式
     */
    addStyles() {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            .notification {
                position: fixed;
                top: 20px;
                right: 20px;
                min-width: 300px;
                max-width: 400px;
                padding: 16px 20px;
                border-radius: 8px;
                color: white;
                font-size: 14px;
                z-index: 10000;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
                display: flex;
                align-items: center;
                gap: 12px;
                animation: notificationSlideIn 0.3s ease-out;
                background: white;
            }

            .notification-success {
                background: #52c41a;
                color: white;
            }

            .notification-error {
                background: #ff4d4f;
                color: white;
            }

            .notification-warning {
                background: #faad14;
                color: white;
            }

            .notification-info {
                background: #4285F4;
                color: white;
            }

            .notification-icon {
                font-size: 20px;
                font-weight: bold;
            }

            .notification-message {
                flex: 1;
                line-height: 1.5;
            }

            .notification-close {
                background: none;
                border: none;
                color: white;
                font-size: 20px;
                cursor: pointer;
                padding: 0;
                width: 20px;
                height: 20px;
                line-height: 20px;
                opacity: 0.8;
            }

            .notification-close:hover {
                opacity: 1;
            }

            .notification-hide {
                animation: notificationSlideOut 0.3s ease-out forwards;
            }

            @keyframes notificationSlideIn {
                from {
                    transform: translateX(100%);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }

            @keyframes notificationSlideOut {
                to {
                    transform: translateX(100%);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
    }
};

// 表单验证器
const Validator = {
    validateFileType(file, allowedTypes) {
        const fileName = file.name.toLowerCase();
        return allowedTypes.some(type => fileName.endsWith(type));
    },

    validateFileSize(file, maxSize) {
        return file.size <= maxSize;
    },

    validateRequired(value) {
        return value !== null && value !== undefined && value.trim() !== '';
    },

    showError(inputElement, message) {
        inputElement.classList.add('input-error');

        const errorElement = document.createElement('div');
        errorElement.className = 'error-message';
        errorElement.textContent = message;

        const parent = inputElement.parentNode;
        if (!parent.querySelector('.error-message')) {
            parent.insertBefore(errorElement, inputElement.nextSibling);
        }
    },

    clearError(inputElement) {
        inputElement.classList.remove('input-error');
        const errorElement = inputElement.parentNode.querySelector('.error-message');
        if (errorElement) {
            errorElement.parentNode.removeChild(errorElement);
        }
    }
};

// 加载状态指示器
const Loading = {
    showButton(buttonElement) {
        buttonElement.classList.add('btn-loading');
        buttonElement.disabled = true;
    },

    hideButton(buttonElement) {
        buttonElement.classList.remove('btn-loading');
        buttonElement.disabled = false;
    },

    showOverlay(message = '处理中...') {
        const overlay = document.createElement('div');
        overlay.className = 'loading-overlay';
        overlay.id = 'globalLoadingOverlay';
        overlay.innerHTML = `
            <div class="loading-content">
                <div class="loading-spinner"></div>
                <p class="loading-message">${message}</p>
            </div>
        `;
        document.body.appendChild(overlay);
    },

    hideOverlay() {
        const overlay = document.getElementById('globalLoadingOverlay');
        if (overlay) {
            document.body.removeChild(overlay);
        }
    }
};

// 性能监控
const Performance = {
    start(label) {
        performance.mark(`${label}-start`);
    },

    end(label) {
        performance.mark(`${label}-end`);
        performance.measure(label, `${label}-start`, `${label}-end`);
        const measure = performance.getEntriesByName(label)[0];
        console.log(`[性能] ${label}: ${measure.duration.toFixed(2)}ms`);

        // 如果超过3秒，显示警告
        if (measure.duration > 3000) {
            console.warn(`[性能警告] ${label} 耗时过长: ${measure.duration.toFixed(2)}ms`);
        }

        return measure.duration;
    },

    async measureAsync(label, fn) {
        this.start(label);
        try {
            const result = await fn();
            this.end(label);
            return result;
        } catch (error) {
            this.end(label);
            throw error;
        }
    }
};

// 导出配置和工具
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CONFIG;
}

// 导出到全局
window.ErrorHandler = ErrorHandler;
window.Notification = Notification;
window.Validator = Validator;
window.Loading = Loading;
window.Performance = Performance;