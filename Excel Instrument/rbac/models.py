from sqlalchemy import Table, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from auth.models import db

role_permission = Table('role_permission', db.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=func.now(), nullable=False)
    
    permissions = relationship('Permission', secondary=role_permission, back_populates='roles')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': [p.code for p in self.permissions]
        }

class Permission(db.Model):
    __tablename__ = 'permissions'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    resource = db.Column(db.String(50), nullable=False)
    action = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=func.now(), nullable=False)
    
    roles = relationship('Role', secondary=role_permission, back_populates='permissions')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'resource': self.resource,
            'action': self.action
        }

class UserRole(db.Model):
    __tablename__ = 'user_roles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey('users.id'), nullable=False, index=True)
    role_id = db.Column(db.Integer, ForeignKey('roles.id'), nullable=False, index=True)
    assigned_at = db.Column(db.DateTime, default=func.now(), nullable=False)
    
    user = relationship('User', backref=db.backref('user_roles', lazy='dynamic'))
    role = relationship('Role', backref=db.backref('user_roles', lazy='dynamic'))
    
    @classmethod
    def assign_role_to_user(cls, user_id, role_name):
        from auth.models import User
        user = User.query.get(user_id)
        role = Role.query.filter_by(name=role_name).first()
        if not user or not role:
            return False
        if cls.query.filter_by(user_id=user_id, role_id=role.id).first():
            return False
        assignment = cls(user_id=user_id, role_id=role.id)
        db.session.add(assignment)
        db.session.commit()
        return True
    
    @classmethod
    def remove_role_from_user(cls, user_id, role_name):
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            return False
        assignment = cls.query.filter_by(user_id=user_id, role_id=role.id).first()
        if assignment:
            db.session.delete(assignment)
            db.session.commit()
        return True
