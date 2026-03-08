from rbac.models import Role, Permission, UserRole
from auth.models import db

def initialize_roles_and_permissions():
    permissions = [
        # Excel操作权限
        ('excel:watermark:add', '添加水印', 'excel', 'add'),
        ('excel:watermark:remove', '移除水印', 'excel', 'remove'),
        ('excel:watermark:manage', '管理水印', 'excel', 'manage'),
        ('excel:convert:word', 'Excel转Word', 'excel', 'convert'),
        ('excel:import', '导入Excel', 'excel', 'import'),
        ('excel:export', '导出Excel', 'excel', 'export'),
        # 用户管理权限
        ('user:view', '查看用户', 'user', 'view'),
        ('user:create', '创建用户', 'user', 'create'),
        ('user:update', '更新用户', 'user', 'update'),
        ('user:delete', '删除用户', 'user', 'delete'),
        ('user:role:assign', '分配角色', 'user', 'role_assign'),
        # 系统管理权限
        ('system:config', '系统配置', 'system', 'config'),
        ('system:logs', '查看日志', 'system', 'logs'),
        ('system:monitor', '系统监控', 'system', 'monitor'),
        # 文件操作权限
        ('file:upload', '上传文件', 'file', 'upload'),
        ('file:download', '下载文件', 'file', 'download'),
        ('file:delete', '删除文件', 'file', 'delete'),
    ]
    
    for code, name, resource, action in permissions:
        if not Permission.query.filter_by(code=code).first():
            perm = Permission(code=code, name=name, resource=resource, action=action)
            db.session.add(perm)
    
    roles_data = {
        'admin': {
            'description': '系统管理员，拥有所有权限',
            'permissions': [p[0] for p in permissions]
        },
        'advanced': {
            'description': '高级用户，拥有所有Excel操作权限',
            'permissions': [
                'excel:watermark:add', 'excel:watermark:remove', 'excel:watermark:manage',
                'excel:convert:word', 'excel:import', 'excel:export',
                'file:upload', 'file:download'
            ]
        },
        'user': {
            'description': '普通用户，基础Excel操作',
            'permissions': [
                'excel:watermark:add', 'excel:convert:word',
                'file:upload', 'file:download'
            ]
        },
        'guest': {
            'description': '访客，只读权限',
            'permissions': ['excel:view', 'file:download']
        }
    }
    
    for role_name, role_info in roles_data.items():
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name, description=role_info['description'])
            db.session.add(role)
        else:
            role.permissions.clear()
        
        for perm_code in role_info['permissions']:
            perm = Permission.query.filter_by(code=perm_code).first()
            if perm:
                role.permissions.append(perm)
    
    db.session.commit()
    print('✓ 角色和权限初始化完成')
