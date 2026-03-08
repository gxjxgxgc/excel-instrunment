/**
 * AuthManager - 统一管理注册、登录、JWT 存取与认证请求
 * 对接后端 auth 接口（Flask-JWT-Extended）
 */

class AuthManager {
    constructor() {
        this.baseUrl = '/api/auth'; // 根据实际后端路由调整
        this.tokenKey = 'auth_token';
        this.userKey = 'auth_user';
    }

    /**
     * 注册新用户
     * @param {string} username 
     * @param {string} password 
     * @returns {Promise<Object>} { success, message, user }
     */
    async register(username, password) {
        try {
            const resp = await fetch(`${this.baseUrl}/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            const data = await resp.json();
            if (!resp.ok) throw new Error(data.msg || '注册失败');
            return { success: true, message: data.msg, user: data.user };
        } catch (err) {
            return { success: false, message: err.message };
        }
    }

    /**
     * 登录
     * @param {string} username 
     * @param {string} password 
     * @returns {Promise<Object>} { success, message, token, user }
     */
    async login(username, password) {
        try {
            const resp = await fetch(`${this.baseUrl}/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            const data = await resp.json();
            if (!resp.ok) throw new Error(data.msg || '登录失败');
            // 存储 token 与用户信息
            localStorage.setItem(this.tokenKey, data.access_token);
            localStorage.setItem(this.userKey, JSON.stringify(data.user));
            return { success: true, message: data.msg, token: data.access_token, user: data.user };
        } catch (err) {
            return { success: false, message: err.message };
        }
    }

    /**
     * 登出
     */
    logout() {
        localStorage.removeItem(this.tokenKey);
        localStorage.removeItem(this.userKey);
    }

    /**
     * 获取当前 token
     * @returns {string|null}
     */
    getToken() {
        return localStorage.getItem(this.tokenKey);
    }

    /**
     * 获取当前用户信息
     * @returns {Object|null}
     */
    getUser() {
        const userStr = localStorage.getItem(this.userKey);
        return userStr ? JSON.parse(userStr) : null;
    }

    /**
     * 获取带认证的请求头
     * @returns {Object}
     */
    getAuthHeader() {
        const token = this.getToken();
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    }

    /**
     * 发起带认证的 GET 请求
     */
    async authGet(url, options = {}) {
        const headers = { ...options.headers, ...this.getAuthHeader() };
        return fetch(url, { ...options, headers });
    }

    /**
     * 发起带认证的 POST 请求
     */
    async authPost(url, body, options = {}) {
        const headers = { 'Content-Type': 'application/json', ...options.headers, ...this.getAuthHeader() };
        return fetch(url, { ...options, method: 'POST', headers, body: JSON.stringify(body) });
    }
}

// 单例导出，方便全局使用
window.AuthManager = AuthManager;