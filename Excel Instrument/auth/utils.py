from flask import request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    create_refresh_token,
    get_jwt,
    get_jwt_identity,
    jwt_required
)
from auth.models import TokenBlacklist, db

jwt = JWTManager()

@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload['jti']
    token = TokenBlacklist.query.filter_by(jti=jti).first()
    return token is not None

def create_tokens(user):
    access_token = create_access_token(
        identity={'user_id': user.id, 'username': user.username},
        additional_claims={'is_admin': user.is_admin}
    )
    refresh_token = create_refresh_token(
        identity={'user_id': user.id, 'username': user.username}
    )
    return {'access_token': access_token, 'refresh_token': refresh_token}

def revoke_token(jti, token_type, user_id, expires_at):
    blacklisted = TokenBlacklist(
        jti=jti,
        token_type=token_type,
        user_id=user_id,
        expires_at=expires_at
    )
    db.session.add(blacklisted)
    db.session.commit()

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return {'message': 'Token已过期', 'error': 'token_expired'}, 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return {'message': 'Token无效', 'error': 'invalid_token'}, 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return {'message': '缺少Token', 'error': 'authorization_required'}, 401
