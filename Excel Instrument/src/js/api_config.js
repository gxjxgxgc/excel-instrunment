/**
 * API 统一配置文件
 * 集中管理所有接口地址、超时、默认请求头等
 */

// 根据部署环境自动切换 BASE_URL
// 开发环境：空字符串或 http://localhost:端口
// 生产环境：部署后的域名
const BASE_URL = (() => {
    // 简单判断：如果当前页面是 localhost 或 IP，则用相对路径或开发地址
    const hostname = window.location.hostname;
    if (hostname === 'localhost' || /\d+\.\d+\.\d+\.\d+/.test(hostname)) {
        return ''; // 开发环境用相对路径
    }
    // 可在此添加生产环境域名
    return ''; // 生产环境根据实际部署填写，例如 'https://api.example.com'
})();

// 接口路径
const API = {
    // 水印相关
    WATERMARK_ADD: '/api/watermark/add',
    WATERMARK_REMOVE: '/api/watermark/remove',
    WATERMARK_MODIFY_BG: '/api/watermark/modify_background',

    // 元数据相关
    METADATA_MODIFY: '/api/metadata/modify',
    METADATA_CLEAR: '/api/metadata/clear',

    // 保护相关
    PROTECTION_ADD_REMOVE: '/api/protection/add_remove',

    // 图片替换
    IMAGE_REPLACE: '/api/image/replace',

    // 格式转换
    CONVERT_FORMAT: '/api/convert/format',

    // 健康检查
    HEALTH_CHECK: '/api/health'
};

// 默认请求配置
const DEFAULT_CONFIG = {
    timeout: 30000, // 30秒
    headers: {
        'Content-Type': 'application/json'
    }
};

// 封装请求函数（可选，便于统一错误处理）
async function apiRequest(endpoint, options = {}) {
    const url = BASE_URL + endpoint;
    const config = {
        ...DEFAULT_CONFIG,
        ...options,
        headers: {
            ...DEFAULT_CONFIG.headers,
            ...options.headers
        }
    };

    try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), config.timeout);
        config.signal = controller.signal;

        const response = await fetch(url, config);
        clearTimeout(timeoutId);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        return await response.json();
    } catch (error) {
        if (error.name === 'AbortError') {
            throw new Error('请求超时');
        }
        throw error;
    }
}

// 导出供其他脚本使用
window.API_CONFIG = {
    BASE_URL,
    API,
    DEFAULT_CONFIG,
    apiRequest
};