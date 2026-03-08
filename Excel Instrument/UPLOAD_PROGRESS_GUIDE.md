# 文件上传进度条使用指南

## 概述

`uploadProgress.js` 提供带可视化进度条的文件上传功能,支持单文件和批量文件上传。

## 引入方式

在HTML文件中引入:
```html
<script src="../../src/js/uploadProgress.js"></script>
```

## 基本用法

### 1. 单文件上传

```javascript
// 创建上传管理器
const uploader = new UploadProgressManager({
    onProgress: (percent, loaded, total) => {
        console.log(`上传进度: ${percent.toFixed(2)}%`);
    },
    onComplete: (file, response) => {
        console.log('上传完成:', file.name);
    },
    onError: (file, error) => {
        console.error('上传失败:', error.message);
    }
});

// 上传文件
const fileInput = document.getElementById('fileInput');
const file = fileInput.files[0];

try {
    const response = await uploader.uploadFile(
        file,
        'http://localhost:8765/insert-watermark'
    );

    const blob = response.response;
    // 处理响应
} catch (error) {
    console.error('上传失败:', error);
}
```

### 2. 快捷函数

```javascript
import { uploadFileWithProgress } from './uploadProgress.js';

try {
    const response = await uploadFileWithProgress(
        file,
        'http://localhost:8765/upload',
        {
            onProgress: (percent) => {
                console.log(`进度: ${percent.toFixed(2)}%`);
            }
        }
    );
} catch (error) {
    console.error('错误:', error);
}
```

### 3. 批量上传

```javascript
const uploader = new UploadProgressManager();

const files = [...fileInput.files];

try {
    const results = await uploader.uploadFiles(
        files,
        'http://localhost:8765/batch-upload',
        {
            onProgress: (overallPercent, loaded, total) => {
                console.log(`总体进度: ${overallPercent.toFixed(2)}%`);
            }
        }
    );

    // 统计结果
    const successCount = results.filter(r => r.success).length;
    const failCount = results.filter(r => !r.success).length;

    console.log(`完成: ${successCount} 成功, ${failCount} 失败`);
} catch (error) {
    console.error('批量上传失败:', error);
}
```

## 配置选项

### UploadProgressManager 构造函数选项

```javascript
const uploader = new UploadProgressManager({
    // 进度条容器ID
    progressBarId: 'uploadProgressBar',
    // 进度文本ID
    progressTextId: 'uploadProgressText',
    // 进度容器ID
    progressContainerId: 'progressContainer',
    // 进度回调
    onProgress: (percent, loaded, total) => {},
    // 完成回调
    onComplete: (file, response) => {},
    // 错误回调
    onError: (file, error) => {},
    // 超时时间(毫秒)
    timeout: 120000
});
```

### uploadFile 上传选项

```javascript
await uploader.uploadFile(file, url, {
    // 表单字段名(默认'file')
    fieldName: 'excelFile',
    // 额外的表单数据
    additionalData: {
        format: 'word',
        keepFormatting: true
    },
    // 请求头
    headers: {
        'Authorization': 'Bearer token'
    },
    // 响应类型
    responseType: 'blob',
    // 超时时间
    timeout: 180000,
    // 下载进度回调
    onDownloadProgress: (percent, loaded, total) => {}
});
```

## 完整示例

### 示例1: 水印功能上传

```javascript
async function uploadWithWatermark(file, watermarkOptions) {
    const uploader = new UploadProgressManager({
        onProgress: (percent, loaded, total) => {
            const loadedMB = (loaded / 1024 / 1024).toFixed(2);
            const totalMB = (total / 1024 / 1024).toFixed(2);
            console.log(`上传中: ${loadedMB}MB / ${totalMB}MB (${percent.toFixed(2)}%)`);
        },
        onComplete: (file, response) => {
            showNotification('水印添加成功!', 'success');
        },
        onError: (file, error) => {
            showNotification(`上传失败: ${error.message}`, 'error');
        }
    });

    try {
        const response = await uploader.uploadFile(
            file,
            'http://localhost:8765/insert-watermark',
            {
                fieldName: 'file',
                additionalData: watermarkOptions,
                onDownloadProgress: (percent) => {
                    console.log(`服务器处理中... ${percent.toFixed(2)}%`);
                }
            }
        );

        // 转换为Blob
        const blob = new Blob([response.response], {
            type: response.headers['Content-Type'] || 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        });

        // 下载文件
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `watermarked_${file.name}`;
        a.click();
        URL.revokeObjectURL(url);

        return blob;
    } catch (error) {
        console.error('上传失败:', error);
        throw error;
    }
}

// 使用
const fileInput = document.getElementById('fileInput');
const watermarkOptions = {
    watermark_type: 'text',
    text: 'CONFIDENTIAL',
    font_size: 36,
    color: '#888888',
    opacity: 0.5,
    rotation: 45,
    position: 'diagonal'
};

uploadWithWatermark(fileInput.files[0], watermarkOptions);
```

### 示例2: 批量转换

```javascript
async function batchConvertFiles(files, targetFormat) {
    const uploader = new UploadProgressManager({
        onProgress: (overallPercent) => {
            // 更新总体进度条
            document.getElementById('overallProgress').textContent = `${overallPercent.toFixed(2)}%`;
        },
        onComplete: (file, response) => {
            console.log(`${file.name} 转换完成`);
        },
        onError: (file, error) => {
            console.error(`${file.name} 转换失败:`, error.message);
        }
    });

    showNotification('开始批量转换...', 'info');

    try {
        const results = await uploader.uploadFiles(
            files,
            'http://localhost:8765/convert-to-word',
            {
                additionalData: {
                    format: targetFormat
                }
            }
        );

        // 统计结果
        const successCount = results.filter(r => r.success).length;
        const failCount = results.filter(r => !r.success).length;

        showNotification(
            `转换完成: ${successCount} 成功, ${failCount} 失败`,
            successCount === results.length ? 'success' : 'warning'
        );

        // 下载成功的文件
        let delay = 0;
        results.forEach(result => {
            if (result.success) {
                setTimeout(() => {
                    const blob = new Blob([result.response.response]);
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `${result.file.name.replace(/\.[^/.]+$/, '')}_converted.docx`;
                    a.click();
                    URL.revokeObjectURL(url);
                }, delay);
                delay += 500;
            }
        });

        return results;
    } catch (error) {
        showNotification('批量转换失败', 'error');
        throw error;
    }
}

// 使用
const fileInput = document.getElementById('fileInput');
batchConvertFiles([...fileInput.files], 'word');
```

### 示例3: 自定义进度条UI

```html
<!-- 自定义UI -->
<div id="myProgressContainer" style="display: none;">
    <div class="progress-header">
        <span>上传中...</span>
        <span id="myProgressText">0%</span>
    </div>
    <div class="progress-bar">
        <div id="myProgressBar" class="progress-fill"></div>
    </div>
    <div id="myUploadDetails"></div>
</div>

<style>
#myProgressContainer {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: white;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    width: 400px;
}

.progress-bar {
    width: 100%;
    height: 20px;
    background: #f0f0f0;
    border-radius: 10px;
    overflow: hidden;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #1890ff, #36cfc9);
    width: 0%;
    transition: width 0.3s ease;
}
</style>

<script>
const uploader = new UploadProgressManager({
    progressContainerId: 'myProgressContainer',
    progressBarId: 'myProgressBar',
    progressTextId: 'myProgressText',
    onProgress: (percent, loaded, total) => {
        const details = document.getElementById('myUploadDetails');
        details.textContent = `${(loaded / 1024 / 1024).toFixed(2)}MB / ${(total / 1024 / 1024).toFixed(2)}MB`;
    }
});
</script>
```

## 集成到现有代码

### 修改现有的fetch上传

**修改前:**
```javascript
const formData = new FormData();
formData.append('file', file);

const response = await fetch('http://localhost:8765/upload', {
    method: 'POST',
    body: formData
});
```

**修改后:**
```javascript
const uploader = new UploadProgressManager({
    onComplete: (file, response) => {
        showNotification('上传成功!', 'success');
    }
});

const response = await uploader.uploadFile(
    file,
    'http://localhost:8765/upload'
);
```

### 在现有功能中使用

#### 水印功能示例

```javascript
// 在add_watermark.html中
document.getElementById('startButton').addEventListener('click', async () => {
    const file = files[0].file;
    const watermarkOptions = {
        watermark_type: 'text',
        text: document.getElementById('watermarkText').value,
        font_size: document.getElementById('fontSize').value,
        color: document.getElementById('color').value,
        opacity: document.getElementById('opacity').value,
        rotation: document.getElementById('rotation').value,
        position: document.getElementById('position').value
    };

    try {
        const uploader = new UploadProgressManager({
            onComplete: () => {
                showNotification('水印添加成功', 'success');
            }
        });

        const response = await uploader.uploadFile(
            file,
            'http://localhost:8765/insert-watermark',
            {
                additionalData: watermarkOptions
            }
        );

        // 下载文件
        const blob = new Blob([response.response]);
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `watermarked_${file.name}`;
        a.click();
        URL.revokeObjectURL(url);
    } catch (error) {
        handleFetchError(error);
    }
});
```

## 注意事项

1. **超时设置**
   - 默认2分钟超时
   - 大文件建议增加超时时间

2. **内存使用**
   - 大文件上传会占用较多内存
   - 建议分批上传大量小文件

3. **错误处理**
   - 建议结合errorHandler.js使用
   - 提供友好的错误提示

4. **浏览器兼容性**
   - 需要支持XMLHttpRequest Level 2
   - 大多数现代浏览器都支持

## API参考

### UploadProgressManager

#### 构造函数
```javascript
new UploadProgressManager(options)
```

#### 方法

- `uploadFile(file, url, options)` - 上传单个文件
- `uploadFiles(files, url, options)` - 批量上传文件
- `show()` - 显示进度条
- `hide()` - 隐藏进度条
- `updateProgress(percent, loaded, total)` - 更新进度
- `cancelAll()` - 取消所有上传

---

**更新日期**: 2026-01-04
**版本**: v1.0
