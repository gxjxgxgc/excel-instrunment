import os
import sys
from flask import Flask
from config import Config
from auth.models import db, User, bcrypt
from rbac.models import Role, Permission, UserRole
from rbac.initializer import initialize_roles_and_permissions

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

def create_admin_user():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        UserRole.assign_role_to_user(admin.id, 'admin')
        print('✓ 创建默认管理员: admin / admin123')
    else:
        print('✓ 管理员用户已存在')

def init_database():
    with app.app_context():
        print('开始初始化数据库...')
        
        os.makedirs('data', exist_ok=True)
        db.create_all()
        print('✓ 数据库表创建完成')
        
        initialize_roles_and_permissions()
        
        create_admin_user()
        
        print('\n✅ 数据库初始化完成!')
        print('默认管理员账号: admin')
        print('默认管理员密码: admin123')
        print('⚠️  请在生产环境中修改默认密码!')

if __name__ == '__main__':
    init_database()
