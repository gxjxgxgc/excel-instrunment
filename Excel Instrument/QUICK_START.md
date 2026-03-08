# 🚀 快速启动指南

## 前置条件
确保您的电脑已安装：
- Python 3.7+
- pip 包管理器

## 🎯 推荐启动方式（一键启动）

### 双击运行 `一键启动服务.bat`

脚本会自动完成以下操作：
- ✅ 清理冲突的端口占用
- ✅ 检查Python环境
- ✅ 检查并安装依赖库
- ✅ 启动后端服务（5000端口）
- ✅ 启动前端服务（8000端口）

启动后，在浏览器中打开：
```
http://localhost:8000/test_watermark_service.html
```

---

## 手动启动步骤（如果自动脚本失败）

### 1️⃣ 安装依赖
打开命令行，进入项目目录，运行：
```bash
pip install flask flask-cors openpyxl Pillow
```

### 2️⃣ 诊断连接问题（推荐）
运行诊断工具检查环境：
```bash
双击 "诊断连接问题.bat"
```

### 3️⃣ 启动后端服务
```bash
python server.py
```
看到以下输出表示启动成功：
```
启动Excel图片水印服务...
服务地址: http://localhost:5000
API接口: http://localhost:5000/add-watermark
健康检查: http://localhost:5000/health
```

### 4️⃣ 启动前端服务
新开一个命令行窗口，运行：
```bash
python -m http.server 8000
```

### 5️⃣ 访问应用
在浏览器中打开：
```
http://localhost:8000/function_pages/watermark/add_watermark_to_images.html
```

## 🎯 使用功能

1. **上传Excel文件**：选择包含图片的.xlsx文件
2. **设置水印**：输入水印文字、选择位置和透明度
3. **开始处理**：点击"开始添加水印"
4. **下载结果**：处理完成后文件会自动下载

## 📁 项目文件说明

- `server.py` - Python后端服务
- `requirements.txt` - Python依赖列表
- `function_pages/watermark/add_watermark_to_images.html` - 前端界面
- `start_services.py` - 一键启动脚本（可选）

## ❓ 常见问题

**Q: 提示"无法连接到服务器"？**
A:
1. 双击运行 `一键启动服务.bat`
2. 或运行 `诊断连接问题.bat` 检查原因
3. 详见 `连接问题解决方案.md`

**Q: 提示"服务离线"？**
A:
1. 确保Python后端服务正在运行
2. 访问 http://localhost:5000/health 测试
3. 查看服务窗口是否有错误信息

**Q: 文件处理失败？**
A:
1. 确保Excel文件包含图片
2. 确保文件不是密码保护的
3. 尝试用简单的文件名测试

**Q: 端口被占用？**
A:
1. 运行 `netstat -ano | findstr :5000` 查看
2. 运行 `taskkill /F /IM python.exe` 清理
3. 或修改 `server.py` 使用其他端口

**Q: 中文字体显示异常？**
A:
1. 后端会自动尝试加载系统字体
2. 会自动回退到默认字体，不影响功能
3. 如需优化字体，请安装中文字体文件

## 🔗 相关文档

- `一键启动服务.bat` - 自动启动所有服务
- `诊断连接问题.bat` - 检查环境配置
- `连接问题解决方案.md` - 详细的故障排除指南
- `test_watermark_service.html` - 可视化测试页面

---

🎉 现在您可以真正地为Excel中的图片添加水印了！