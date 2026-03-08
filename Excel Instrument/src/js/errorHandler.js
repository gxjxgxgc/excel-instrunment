/**
 * 统一错误处理工具
 * 
 * 提供统一的错误处理和用户友好的错误提示
 */

// 全局错误日志
window.errorLog = window.errorLog || [];

/**
 * 错误类型枚举
 */
const ErrorTypes = {
    NETWORK_ERROR: 'NETWORK_ERROR',           // 网络错误
    TIMEOUT_ERROR: 'TIMEOUT_ERROR',             // 超时错误
    SERVER_ERROR: 'SERVER_ERROR',               // 服务器错误
    CLIENT_ERROR: 'CLIENT_ERROR',               // 客户端错误
    VALIDATION_ERROR: 'VALIDATION_ERROR',       // 验证错误
    FILE_TOO_LARGE: 'FILE_TOO_LARGE',           // 文件过大
    UNAUTHORIZED: 'UNAUTHORIZED',               // 未授权
    UNKNOWN_ERROR: 'UNKNOWN_ERROR'              // 未知错误
};

/**
 * 处理fetch错误
 * 
 * @param {Error} error - 错误对象
 * @param {Object} options - 可选配置
 * @param {boolean} options.showNotification - 是否显示通知 (默认true)
 * @param {boolean} options.logToConsole - 是否记录到控制台 (默认true)
 * @param {Function} options.onError - 自定义错误回调
 * @returns {Object} 错误信息对象
 */
function handleFetchError(error, options = {}) {
    const {
        showNotification = true,
        logToConsole = true,
        onError = null
    } = options;

    let message = '操作失败';
    let errorType = ErrorTypes.UNKNOWN_ERROR;
    let details = '';

    // 分析错误类型
    if (error.name === 'AbortError') {
        message = '请求超时,请稍后重试';
        errorType = ErrorTypes.TIMEOUT_ERROR;
    } else if (error.message && error.message.includes('Failed to fetch')) {
        message = '无法连接到服务器,请检查服务是否启动';
        errorType = ErrorTypes.NETWORK_ERROR;
        details = '服务器地址: http://localhost:8765';
    } else if (error.message && error.message.includes('413')) {
        message = '文件过大,请选择更小的文件';
        errorType = ErrorTypes.FILE_TOO_LARGE;
        details = '最大支持100MB';
    } else if (error.message && error.message.includes('400')) {
        message = '请求参数错误,请检查输入';
        errorType = ErrorTypes.CLIENT_ERROR;
    } else if (error.message && error.message.includes('401') || error.message && error.message.includes('403')) {
        message = '未授权,请先登录';
        errorType = ErrorTypes.UNAUTHORIZED;
    } else if (error.message && error.message.includes('500')) {
        message = '服务器内部错误,请联系管理员';
        errorType = ErrorTypes.SERVER_ERROR;
    } else if (error.message) {
        message = error.message;
        details = error.message;
    }

    // 记录到控制台
    if (logToConsole) {
        console.error(`[${errorType}] ${message}`, error);
    }

    // 记录到全局错误日志
    window.errorLog.push({
        time: new Date().toISOString(),
        type: errorType,
        message: message,
        details: details,
        stack: error.stack,
        url: window.location.href
    });

    // 只保留最近100条错误日志
    if (window.errorLog.length > 100) {
        window.errorLog = window.errorLog.slice(-100);
    }

    // 显示通知
    if (showNotification) {
        showNotification(message, 'error');
    }

    // 调用自定义错误回调
    if (onError && typeof onError === 'function') {
        onError({
            type: errorType,
            message: message,
            details: details,
            originalError: error
        });
    }

    return {
        type: errorType,
        message: message,
        details: details
    };
}

/**
 * 处理API响应错误
 * 
 * @param {Response} response - fetch响应对象
 * @param {Object} options - 可选配置
 * @returns {Promise<Error>} 返回错误Promise
 */
async function handleApiResponseError(response, options = {}) {
    const {
        showMessage = true,
        logToConsole = true
    } = options;

    let errorData = null;
    let message = `请求失败 (${response.status})`;

    try {
        errorData = await response.json();
        if (errorData && errorData.message) {
            message = errorData.message;
        } else if (errorData && errorData.error) {
            message = errorData.error;
        }
    } catch (e) {
        // JSON解析失败,使用默认消息
        message = getHttpStatusMessage(response.status);
    }

    const error = new Error(message);
    error.status = response.status;
    error.data = errorData;

    if (logToConsole) {
        console.error(`API错误: ${response.status} ${response.statusText}`, errorData);
    }

    if (showMessage) {
        showNotification(message, 'error');
    }

    throw error;
}

/**
 * 获取HTTP状态码对应的错误消息
 * 
 * @param {number} status - HTTP状态码
 * @returns {string} 错误消息
 */
function getHttpStatusMessage(status) {
    const messages = {
        400: '请求参数错误',
        401: '未授权,请先登录',
        403: '禁止访问',
        404: '接口不存在',
        405: '请求方法不允许',
        413: '文件过大',
        415: '不支持的媒体类型',
        429: '请求过于频繁',
        500: '服务器内部错误',
        502: '网关错误',
        503: '服务不可用',
        504: '网关超时'
    };

    return messages[status] || `请求失败 (${status})`;
}

/**
 * 增强版fetch包装器
 * 
 * @param {string} url - 请求URL
 * @param {Object} options - fetch选项
 * @param {Object} errorOptions - 错误处理选项
 * @returns {Promise<Response>} fetch响应
 */
async function safeFetch(url, options = {}, errorOptions = {}) {
    try {
        const response = await fetch(url, options);

        if (!response.ok) {
            await handleApiResponseError(response, errorOptions);
        }

        return response;
    } catch (error) {
        if (error.status) {
            // 已经是API错误,直接抛出
            throw error;
        }
        // 其他错误,统一处理
        handleFetchError(error, errorOptions);
        throw error;
    }
}

/**
 * 获取错误统计信息
 * 
 * @returns {Object} 错误统计
 */
function getErrorStats() {
    if (window.errorLog.length === 0) {
        return {
            total: 0,
            byType: {},
            recent: null
        };
    }

    const byType = {};
    window.errorLog.forEach(error => {
        if (!byType[error.type]) {
            byType[error.type] = 0;
        }
        byType[error.type]++;
    });

    return {
        total: window.errorLog.length,
        byType: byType,
        recent: window.errorLog[window.errorLog.length - 1]
    };
}

/**
 * 清除错误日志
 */
function clearErrorLog() {
    window.errorLog = [];
    console.log('错误日志已清除');
}

/**
 * 导出错误日志
 * 
 * @returns {string} JSON格式的错误日志
 */
function exportErrorLog() {
    return JSON.stringify(window.errorLog, null, 2);
}

/**
 * 显示通知(需要页面中有showNotification函数)
 * 
 * @param {string} message - 消息内容
 * @param {string} type - 消息类型 (info, success, error, warning)
 */
function showNotification(message, type = 'info') {
    // 检查页面中是否有showNotification函数
    if (typeof window.showNotification === 'function') {
        window.showNotification(message, type);
        return;
    }

    // 如果没有,创建一个简单的通知
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === 'error' ? '#ff4d4f' : type === 'success' ? '#52c41a' : '#1890ff'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        font-size: 14px;
        max-width: 400px;
        word-wrap: break-word;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.3s';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// 导出
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        ErrorTypes,
        handleFetchError,
        handleApiResponseError,
        safeFetch,
        getErrorStats,
        clearErrorLog,
        exportErrorLog
    };
}
