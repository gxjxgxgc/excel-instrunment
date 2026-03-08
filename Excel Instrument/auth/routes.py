import re
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt
from auth.models import User, TokenBlacklist, db
from auth.utils import create_tokens, revoke_token
from functools import wraps

auth_bp = Blueprint('auth', __name__)

def validate_password(password):
    if len(password) < 8:
        return False, "密码长度至少8位"
    if not re.search(r'[A-Za-z]', password):
        return False, "密码需包含字母"
    if not re.search(r'\d', password):
        return False, "密码需包含数字"
    return True, ""

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if not claims.get('is_admin'):
            return {'message': '需要管理员权限'}, 403
        return fn(*args, **kwargs)
    return wrapper

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if not username or not email or not password:
        return {'message': '用户名、邮箱和密码不能为空'}, 400
    
    is_valid, msg = validate_password(password)
    if not is_valid:
        return {'message': msg}, 400
    
    if User.query.filter_by(username=username).first():
        return {'message': '用户名已存在'}, 400
    
    if User.query.filter_by(email=email).first():
        return {'message': '邮箱已被注册'}, 400
    
    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    
    return {'message': '注册成功', 'user': user.to_dict()}, 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return {'message': '用户名或密码错误'}, 401
    
    if not user.is_active:
        return {'message': '账户已被禁用'}, 403
    
    tokens = create_tokens(user)
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    return {'message': '登录成功', 'tokens': tokens, 'user': user.to_dict()}, 200

@auth_bp.route('/refresh', methods=['POST'])
def refresh():
    from flask_jwt_extended import get_jwt
    token = get_jwt()
    revoke_token(
        jti=token['jti'],
        token_type='refresh',
        user_id=token['sub']['user_id'],
        expires_at=datetime.fromtimestamp(token['exp'])
    )
    
    user = User.query.get(token['sub']['user_id'])
    tokens = create_tokens(user)
    return {'tokens': tokens}, 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    token = get_jwt()
    revoke_token(
        jti=token['jti'],
        token_type='access',
        user_id=token['sub']['user_id'],
        expires_at=datetime.fromtimestamp(token['exp'])
    )
    return {'message': '登出成功'}, 200

@auth_bp.route('/profile', methods=['GET'])
def profile():
    from flask_jwt_extended import get_jwt_identity
    identity = get_jwt_identity()
    user = User.query.get(identity['user_id'])
    return {'user': user.to_dict()}, 200
