# Excel工具箱企业级升级部署指南

## 概述
本次升级为Excel工具箱添加了完整的企业级功能：
- JWT用户认证
- RBAC权限控制
- Redis缓存
- Celery异步任务
- Prometheus监控
- Sentry错误追踪

## 安装步骤

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量
复制 `.env` 文件并根据需要修改配置：
```bash
# 必须修改的配置
SECRET_KEY=your-production-secret-key
JWT_SECRET_KEY=your-jwt-secret-key

# 可选配置
DATABASE_URL=postgresql://user:pass@localhost:5432/db
SENTRY_DSN=https://...
```

### 3. 初始化数据库
```bash
python init_db.py
```

这会创建数据库表、初始化角色和权限，并创建默认管理员账号。

### 4. 启动服务

#### 开发环境
```bash
# 启动Flask应用
python server_v2.py

# 启动Celery Worker (新终端)
celery -A tasks.celery_config worker --loglevel=info

# 启动Celery Beat (新终端)
celery -A tasks.celery_config beat --loglevel=info
```

#### 生产环境
```bash
# 启动所有服务
gunicorn -w 4 -b 0.0.0.0:5000 server_v2:app
```

## Docker部署

### 使用Docker Compose
```bash
# 构建镜像
docker-compose build

# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 服务端口
- Flask应用: 5000
- Redis: 6379
- PostgreSQL: 5432
- Prometheus: 9090
- Grafana: 3000

## API使用

### 认证相关
- POST `/api/auth/register` - 用户注册
- POST `/api/auth/login` - 用户登录
- POST `/api/auth/refresh` - 刷新Token
- POST `/api/auth/logout` - 用户登出
- GET `/api/auth/profile` - 获取用户信息

### Excel操作
- POST `/insert-watermark` - 插入水印（需要认证）
- POST `/convert-to-word` - Excel转Word（需要认证）

### 监控相关
- GET `/health` - 健康检查
- GET `/metrics` - Prometheus指标

## 权限系统

### 角色类型
- `admin` - 系统管理员，拥有所有权限
- `advanced` - 高级用户，所有Excel操作权限
- `user` - 普通用户，基础操作
- `guest` - 访客，只读权限

### 权限代码示例
```python
from flask_jwt_extended import jwt_required
from rbac import permission_required

@app.route('/protected')
@jwt_required()
@permission_required('excel:watermark:add')
def protected_endpoint():
    return {'message': 'success'}
```

## 监控和告警

### Prometheus配置
访问 http://localhost:9090 查看指标

### Grafana配置
访问 http://localhost:3000
- 默认用户: admin
- 默认密码: admin

### Sentry配置
在 `.env` 中设置 `SENTRY_DSN` 即可启用错误追踪。

## 默认账号
- 用户名: `admin`
- 密码: `admin123`

⚠️ **重要**: 生产环境请立即修改默认密码！

## 注意事项

1. 确保Redis和PostgreSQL服务已启动（或使用Docker Compose）
2. 修改 `.env` 文件中的所有密钥配置
3. 配置Sentry DSN以启用错误追踪
4. 定期备份数据库
5. 根据实际需求调整Celery Worker数量

## 故障排查

### 数据库连接失败
检查 `DATABASE_URL` 配置是否正确

### Redis连接失败
检查Redis服务是否运行，端口是否正确

### Celery任务不执行
确认Celery Worker已启动，并查看Worker日志

### 监控指标不显示
确认Prometheus配置正确，并检查 `/metrics` 端点
