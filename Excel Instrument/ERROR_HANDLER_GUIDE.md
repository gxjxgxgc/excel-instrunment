# 错误处理工具使用指南

## 概述

`errorHandler.js` 提供统一的错误处理和用户友好的错误提示功能。

## 引入方式

在HTML文件中引入:
```html
<script src="../../src/js/errorHandler.js"></script>
```

## 核心功能

### 1. handleFetchError - 处理fetch错误

用于处理fetch API调用中的错误,提供友好的错误提示。

#### 基本用法

```javascript
try {
    const response = await fetch('http://localhost:8765/api/endpoint', {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || '请求失败');
    }

    const blob = await response.blob();
    // 处理成功
} catch (error) {
    handleFetchError(error);
}
```

#### 高级用法 - 自定义选项

```javascript
try {
    const response = await fetch(url, options);
    if (!response.ok) {
        throw new Error('请求失败');
    }
} catch (error) {
    handleFetchError(error, {
        showNotification: true,      // 显示通知 (默认true)
        logToConsole: true,          // 记录到控制台 (默认true)
        onError: (errorInfo) => {     // 自定义错误回调
            console.log('错误类型:', errorInfo.type);
            console.log('错误消息:', errorInfo.message);
            console.log('错误详情:', errorInfo.details);
        }
    });
}
```

### 2. safeFetch - 增强版fetch

自动处理响应错误的fetch包装器。

#### 基本用法

```javascript
try {
    const response = await safeFetch('http://localhost:8765/api/endpoint', {
        method: 'POST',
        body: formData
    });

    // response.ok为true,可以直接使用
    const blob = await response.blob();
} catch (error) {
    // 错误已经被处理,显示通知并记录日志
    console.log('发生错误:', error);
}
```

#### 高级用法

```javascript
const response = await safeFetch(
    'http://localhost:8765/api/endpoint',
    {
        method: 'POST',
        body: formData
    },
    {
        showMessage: true,      // 显示错误消息
        logToConsole: true      // 记录到控制台
    }
);
```

### 3. handleApiResponseError - 处理API响应错误

专门处理API响应中的错误状态码。

```javascript
const response = await fetch('http://localhost:8765/api/endpoint');

if (!response.ok) {
    // 统一处理API错误
    await handleApiResponseError(response, {
        showMessage: true,
        logToConsole: true
    });
}

// 处理成功响应
```

### 4. 错误日志管理

#### 获取错误统计

```javascript
const stats = getErrorStats();
console.log('总错误数:', stats.total);
console.log('按类型统计:', stats.byType);
console.log('最近错误:', stats.recent);
```

#### 导出错误日志

```javascript
const errorLogJson = exportErrorLog();
console.log(errorLogJson);

// 保存到文件
const blob = new Blob([errorLogJson], {type: 'application/json'});
const url = URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'error_log.json';
a.click();
```

#### 清除错误日志

```javascript
clearErrorLog();
```

## 错误类型

```javascript
ErrorTypes = {
    NETWORK_ERROR: 'NETWORK_ERROR',      // 网络错误
    TIMEOUT_ERROR: 'TIMEOUT_ERROR',        // 超时错误
    SERVER_ERROR: 'SERVER_ERROR',          // 服务器错误 (500)
    CLIENT_ERROR: 'CLIENT_ERROR',          // 客户端错误 (4xx)
    VALIDATION_ERROR: 'VALIDATION_ERROR',  // 验证错误 (400)
    FILE_TOO_LARGE: 'FILE_TOO_LARGE',      // 文件过大 (413)
    UNAUTHORIZED: 'UNAUTHORIZED',          // 未授权 (401, 403)
    UNKNOWN_ERROR: 'UNKNOWN_ERROR'         // 未知错误
}
```

## 完整示例

### 示例1: 基本文件上传

```javascript
async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await safeFetch(
            'http://localhost:8765/upload',
            {
                method: 'POST',
                body: formData
            }
        );

        const result = await response.json();
        showNotification('上传成功', 'success');
        return result;
    } catch (error) {
        // 错误已被自动处理
        console.log('上传失败');
    }
}
```

### 示例2: 自定义错误处理

```javascript
async function convertFile(file, format) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('format', format);

    try {
        const response = await safeFetch(
            'http://localhost:8765/convert',
            {
                method: 'POST',
                body: formData
            }
        );

        return await response.blob();
    } catch (error) {
        // 自定义错误处理
        handleFetchError(error, {
            onError: (errorInfo) => {
                if (errorInfo.type === ErrorTypes.FILE_TOO_LARGE) {
                    showFileTooLargeDialog();
                } else if (errorInfo.type === ErrorTypes.NETWORK_ERROR) {
                    showNetworkErrorDialog();
                }
            }
        });
        throw error;
    }
}
```

### 示例3: 批量操作错误处理

```javascript
async function processFiles(files) {
    const results = {
        success: [],
        failed: []
    };

    for (const file of files) {
        try {
            const response = await safeFetch(
                'http://localhost:8765/process',
                {
                    method: 'POST',
                    body: formData
                }
            );

            const result = await response.json();
            results.success.push({file, result});
        } catch (error) {
            results.failed.push({
                file,
                error: error.message
            });
            // 错误已被记录和通知
        }
    }

    // 显示统计
    showNotification(
        `处理完成: ${results.success.length} 成功, ${results.failed.length} 失败`,
        'info'
    );

    return results;
}
```

## 在现有代码中集成

### 修改现有fetch调用

**修改前:**
```javascript
const response = await fetch(url, options);
if (!response.ok) {
    throw new Error('请求失败');
}
```

**修改后:**
```javascript
// 方法1: 使用safeFetch
const response = await safeFetch(url, options);

// 方法2: 使用原fetch + 错误处理
const response = await fetch(url, options);
if (!response.ok) {
    await handleApiResponseError(response);
}
```

### 在现有try-catch中集成

**修改前:**
```javascript
try {
    const response = await fetch(url, options);
    if (!response.ok) {
        throw new Error('请求失败');
    }
} catch (error) {
    console.error(error);
    alert('操作失败');
}
```

**修改后:**
```javascript
try {
    const response = await safeFetch(url, options);
    // 处理成功
} catch (error) {
    // 错误已被自动处理,包含:
    // - 友好的用户提示
    // - 控制台日志
    // - 全局错误记录
    console.log('发生错误:', error);
}
```

## 最佳实践

1. **优先使用safeFetch**
   - 自动处理响应错误
   - 减少重复代码

2. **提供有意义的上下文**
   ```javascript
   try {
       // 操作
   } catch (error) {
       handleFetchError(error, {
           onError: (errorInfo) => {
               // 根据错误类型执行特定操作
           }
       });
   }
   ```

3. **定期检查错误日志**
   ```javascript
   // 定期导出错误日志分析
   const stats = getErrorStats();
   console.log('错误统计:', stats);
   ```

4. **自定义错误提示**
   ```javascript
   handleFetchError(error, {
       showNotification: false,  // 禁用默认通知
       onError: (errorInfo) => {
           // 显示自定义错误UI
           showErrorDialog(errorInfo);
       }
   });
   ```

## 注意事项

1. **showNotification函数依赖**
   - 如果页面中有`showNotification`函数,将使用它
   - 否则使用内置的简单通知

2. **错误日志大小限制**
   - 默认保留最近100条错误
   - 自动删除旧日志

3. **浏览器兼容性**
   - 需要现代浏览器(支持ES6+)
   - fetch API支持

## 相关文件

- `src/js/errorHandler.js` - 错误处理工具
- `src/js/utils.js` - 其他工具函数(可选)
- 各功能页面HTML - 使用示例

---

**更新日期**: 2026-01-04
**版本**: v1.0
