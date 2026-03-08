from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from rbac.models import UserRole, Role, Permission
from auth.models import User

def permission_required(permission_code):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            identity = get_jwt_identity()
            if not identity:
                return jsonify({'message': '未认证'}), 401
            
            user_id = identity['user_id']
            user = User.query.get(user_id)
            if user.is_admin:
                return fn(*args, **kwargs)
            
            has_permission = Permission.query.join(
                Role, Permission.roles
            ).join(
                UserRole, UserRole.role_id == Role.id
            ).filter(
                UserRole.user_id == user_id,
                Permission.code == permission_code
            ).first() is not None
            
            if not has_permission:
                return jsonify({'message': '权限不足'}), 403
            
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def role_required(role_name):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            identity = get_jwt_identity()
            if not identity:
                return jsonify({'message': '未认证'}), 401
            
            user_id = identity['user_id']
            user = User.query.get(user_id)
            if user.is_admin:
                return fn(*args, **kwargs)
            
            has_role = UserRole.query.join(
                Role, UserRole.role_id == Role.id
            ).filter(
                UserRole.user_id == user_id,
                Role.name == role_name
            ).first() is not None
            
            if not has_role:
                return jsonify({'message': '需要' + role_name + '角色'}), 403
            
            return fn(*args, **kwargs)
        return wrapper
    return decorator
