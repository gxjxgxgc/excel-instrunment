# Excel水印服务快速测试指南

## 一键启动测试

### 方式1: 使用测试页面（推荐）

1. **启动后端服务**
```bash
cd "c:\Users\Administrator\Desktop\Excel Instrument"
python server.py
```
等待看到：`✅ Flask服务启动成功`

2. **启动HTTP服务器**
```bash
# 在新的终端窗口中执行
cd "c:\Users\Administrator\Desktop\Excel Instrument"
python -m http.server 8000
```
或双击：`启动服务器.bat`

3. **打开测试页面**
在浏览器中访问：
```
http://localhost:8000/test_watermark_service.html
```

4. **运行测试**
点击"运行所有测试"按钮，系统将自动：
- ✓ 测试服务连通性
- ✓ 测试CORS配置
- ✓ 测试水印功能（需要先选择文件）

### 方式2: 使用Python测试脚本

```bash
cd "c:\Users\Administrator\Desktop\Excel Instrument"
python test_watermark_service.py
```

### 方式3: 手动命令行测试

#### 1. 健康检查
```bash
curl http://localhost:5000/health
```

预期输出：
```json
{"service":"Excel水印服务","status":"healthy"}
```

#### 2. 服务信息
```bash
curl http://localhost:5000/info
```

#### 3. CORS测试
```bash
curl -X OPTIONS http://localhost:5000/add-watermark ^
  -H "Origin: http://localhost:8000" ^
  -H "Access-Control-Request-Method: POST" -v
```

#### 4. 上传测试（需要测试文件）
```bash
curl -X POST http://localhost:5000/add-watermark ^
  -F "file=@测试文件.xlsx" ^
  -F "text=测试水印" ^
  -F "position=diagonal" ^
  -F "opacity=0.3" ^
  --output result.xlsx
```

## 测试文件准备

### 创建简单的测试Excel文件

方法1: 使用现有文件
```
c:\Users\Administrator\Desktop\Excel Instrument\批量修改文件内容_模板文件.xlsx
```

方法2: 创建新文件
1. 打开Excel
2. 插入一张图片（插入 -> 图片）
3. 保存为test.xlsx

## 常见问题快速解决

### 问题1: 端口已被占用
```bash
# 查看占用情况
netstat -ano | findstr 5000

# 如果需要终止进程（PID）
taskkill /PID <进程ID> /F
```

### 问题2: 服务未响应
1. 确认后端服务正在运行
2. 检查浏览器控制台（F12）的错误信息
3. 查看Python服务的日志输出

### 问题3: CORS错误
```bash
# 确保已重启后端服务以应用新的CORS配置
# 按 Ctrl+C 停止服务，然后重新运行：
python server.py
```

### 问题4: 字体加载警告
这是正常现象，服务会自动使用默认字体。不影响功能。

## 预期测试结果

### 成功标志
- ✅ 健康检查通过
- ✅ CORS配置正确
- ✅ 文件上传成功
- ✅ 水印添加成功
- ✅ 文件自动下载

### 检查清单
- [ ] 后端服务运行正常（看到服务启动消息）
- [ ] HTTP服务器运行正常（能访问localhost:8000）
- [ ] 测试页面可以打开
- [ ] 健康检查返回"healthy"状态
- [ ] 可以成功上传包含图片的Excel文件
- [ ] 处理后的文件自动下载
- [ ] 下载的文件包含水印

## 下一步

测试通过后，访问主功能页面：
```
http://localhost:8000/function_pages/watermark/add_watermark_to_images.html
```

开始使用Excel水印功能！

## 技术支持

如遇到问题，请检查：
1. Python版本：需要Python 3.7+
2. 依赖库：已安装flask, flask-cors, openpyxl, pillow
3. 文件权限：确保有读写权限
4. 防火墙：确保允许localhost访问

查看详细修复说明：
- `WATERMARK_FIX_SUMMARY.md` - 完整修复报告
- `server.py` - 后端服务代码
- `test_watermark_service.py` - Python测试脚本
- `test_watermark_service.html` - HTML测试页面
