/**
 * 文件上传进度管理工具
 * 
 * 提供带进度条的文件上传功能
 */

class UploadProgressManager {
    constructor(options = {}) {
        this.options = {
            progressBarId: options.progressBarId || 'uploadProgressBar',
            progressTextId: options.progressTextId || 'uploadProgressText',
            progressContainerId: options.progressContainerId || 'progressContainer',
            onProgress: options.onProgress || null,
            onComplete: options.onComplete || null,
            onError: options.onError || null,
            timeout: options.timeout || 120000 // 默认2分钟超时
        };

        this.currentUploads = new Map();
        this.initUI();
    }

    /**
     * 初始化UI元素
     */
    initUI() {
        this.progressBar = document.getElementById(this.options.progressBarId);
        this.progressText = document.getElementById(this.options.progressTextId);
        this.progressContainer = document.getElementById(this.options.progressContainerId);

        if (!this.progressContainer) {
            // 如果没有进度容器,创建一个
            this.createProgressContainer();
        }
    }

    /**
     * 创建进度条容器
     */
    createProgressContainer() {
        const container = document.createElement('div');
        container.id = this.options.progressContainerId;
        container.style.cssText = `
            display: none;
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            padding: 20px 30px;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.2);
            z-index: 10000;
            min-width: 400px;
        `;

        const title = document.createElement('div');
        title.textContent = '文件上传中...';
        title.style.cssText = `
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 15px;
            color: #1890ff;
        `;

        const progressBar = document.createElement('div');
        progressBar.id = this.options.progressBarId;
        progressBar.style.cssText = `
            width: 100%;
            height: 20px;
            background: #f0f0f0;
            border-radius: 10px;
            overflow: hidden;
            margin-bottom: 10px;
        `;

        const progressFill = document.createElement('div');
        progressFill.className = 'progress-fill';
        progressFill.style.cssText = `
            height: 100%;
            background: linear-gradient(90deg, #1890ff, #36cfc9);
            width: 0%;
            transition: width 0.3s ease;
            border-radius: 10px;
        `;

        const progressText = document.createElement('div');
        progressText.id = this.options.progressTextId;
        progressText.textContent = '0%';
        progressText.style.cssText = `
            text-align: center;
            font-size: 14px;
            color: #666;
            margin-bottom: 15px;
        `;

        const detailsText = document.createElement('div');
        detailsText.className = 'upload-details';
        detailsText.style.cssText = `
            font-size: 12px;
            color: #999;
            text-align: center;
        `;

        progressBar.appendChild(progressFill);
        container.appendChild(title);
        container.appendChild(progressBar);
        container.appendChild(progressText);
        container.appendChild(detailsText);
        document.body.appendChild(container);

        this.progressContainer = container;
        this.progressBar = progressBar;
        this.progressText = progressText;
        this.detailsText = detailsText;
    }

    /**
     * 显示进度条
     */
    show() {
        if (this.progressContainer) {
            this.progressContainer.style.display = 'block';
        }
    }

    /**
     * 隐藏进度条
     */
    hide() {
        if (this.progressContainer) {
            this.progressContainer.style.display = 'none';
        }
    }

    /**
     * 更新进度
     * 
     * @param {number} percent - 百分比 (0-100)
     * @param {number} loaded - 已上传字节数
     * @param {number} total - 总字节数
     */
    updateProgress(percent, loaded, total) {
        const progressFill = this.progressBar.querySelector('.progress-fill');
        if (progressFill) {
            progressFill.style.width = `${percent}%`;
        }

        if (this.progressText) {
            this.progressText.textContent = `${Math.round(percent)}%`;
        }

        if (this.detailsText) {
            const loadedMB = (loaded / 1024 / 1024).toFixed(2);
            const totalMB = (total / 1024 / 1024).toFixed(2);
            this.detailsText.textContent = `已上传: ${loadedMB}MB / ${totalMB}MB`;
        }

        // 调用自定义进度回调
        if (this.options.onProgress) {
            this.options.onProgress(percent, loaded, total);
        }
    }

    /**
     * 上传文件
     * 
     * @param {File} file - 要上传的文件
     * @param {string} url - 上传URL
     * @param {Object} options - 上传选项
     * @returns {Promise<Response>} 上传响应
     */
    uploadFile(file, url, options = {}) {
        return new Promise((resolve, reject) => {
            const formData = new FormData();

            // 添加文件
            if (options.fieldName) {
                formData.append(options.fieldName, file);
            } else {
                formData.append('file', file);
            }

            // 添加额外字段
            if (options.additionalData) {
                Object.keys(options.additionalData).forEach(key => {
                    formData.append(key, options.additionalData[key]);
                });
            }

            const xhr = new XMLHttpRequest();

            // 设置超时
            xhr.timeout = options.timeout || this.options.timeout;

            // 上传进度
            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    const percent = (e.loaded / e.total) * 100;
                    this.updateProgress(percent, e.loaded, e.total);
                }
            });

            // 下载进度
            xhr.addEventListener('progress', (e) => {
                if (e.lengthComputable && options.onDownloadProgress) {
                    const percent = (e.loaded / e.total) * 100;
                    options.onDownloadProgress(percent, e.loaded, e.total);
                }
            });

            // 上传完成
            xhr.addEventListener('load', () => {
                if (xhr.status >= 200 && xhr.status < 300) {
                    this.hide();

                    // 调用完成回调
                    if (this.options.onComplete) {
                        this.options.onComplete(file, xhr);
                    }

                    // 返回响应对象
                    const response = {
                        status: xhr.status,
                        statusText: xhr.statusText,
                        response: xhr.response,
                        headers: this.parseHeaders(xhr.getAllResponseHeaders())
                    };

                    resolve(response);
                } else {
                    this.handleError(file, xhr);
                    reject(new Error(`HTTP ${xhr.status}`));
                }
            });

            // 错误处理
            xhr.addEventListener('error', () => {
                this.hide();
                const error = new Error('网络错误');
                if (this.options.onError) {
                    this.options.onError(file, error);
                }
                reject(error);
            });

            // 超时处理
            xhr.addEventListener('timeout', () => {
                this.hide();
                const error = new Error('请求超时');
                if (this.options.onError) {
                    this.options.onError(file, error);
                }
                reject(error);
            });

            // 中止处理
            xhr.addEventListener('abort', () => {
                this.hide();
                const error = new Error('请求已取消');
                if (this.options.onError) {
                    this.options.onError(file, error);
                }
                reject(error);
            });

            // 开始上传
            this.show();
            this.updateProgress(0, 0, file.size);
            xhr.open('POST', url);
            xhr.responseType = options.responseType || 'blob';

            // 设置请求头
            if (options.headers) {
                Object.keys(options.headers).forEach(key => {
                    xhr.setRequestHeader(key, options.headers[key]);
                });
            }

            xhr.send(formData);
        });
    }

    /**
     * 批量上传文件
     * 
     * @param {File[]} files - 文件数组
     * @param {string} url - 上传URL
     * @param {Object} options - 上传选项
     * @returns {Promise<Array>} 上传结果数组
     */
    async uploadFiles(files, url, options = {}) {
        const results = [];
        const totalFiles = files.length;

        for (let i = 0; i < files.length; i++) {
            const file = files[i];

            try {
                const response = await this.uploadFile(file, url, {
                    ...options,
                    onProgress: options.onProgress ?
                        (percent, loaded, total) => {
                            // 计算整体进度
                            const overallPercent = ((i + percent / 100) / totalFiles) * 100;
                            options.onProgress(overallPercent, loaded, total * totalFiles);
                        } : null
                });

                results.push({
                    file: file,
                    success: true,
                    response: response
                });
            } catch (error) {
                results.push({
                    file: file,
                    success: false,
                    error: error
                });
            }
        }

        return results;
    }

    /**
     * 处理错误
     */
    handleError(file, xhr) {
        this.hide();

        let errorMessage = `上传失败: ${file.name}`;

        if (xhr.status === 413) {
            errorMessage = '文件过大,请选择更小的文件';
        } else if (xhr.status === 500) {
            errorMessage = '服务器错误,请稍后重试';
        } else if (xhr.status === 404) {
            errorMessage = '接口不存在';
        }

        console.error(`上传错误: ${xhr.status} ${xhr.statusText}`, xhr.response);

        if (this.options.onError) {
            this.options.onError(file, new Error(errorMessage));
        }
    }

    /**
     * 解析响应头
     */
    parseHeaders(headersString) {
        const headers = {};
        if (!headersString) {
            return headers;
        }

        headersString.split('\r\n').forEach(line => {
            const parts = line.split(': ');
            if (parts.length === 2) {
                headers[parts[0]] = parts[1];
            }
        });

        return headers;
    }

    /**
     * 取消所有上传
     */
    cancelAll() {
        this.currentUploads.forEach(xhr => {
            if (xhr && xhr.abort) {
                xhr.abort();
            }
        });
        this.currentUploads.clear();
        this.hide();
    }
}

// 快捷函数
function uploadFileWithProgress(file, url, options = {}) {
    const manager = new UploadProgressManager(options);
    return manager.uploadFile(file, url, options);
}

// 导出
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        UploadProgressManager,
        uploadFileWithProgress
    };
}
