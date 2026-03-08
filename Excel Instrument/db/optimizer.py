from functools import wraps
from sqlalchemy import or_
from auth.models import db, User
from rbac.models import Role, Permission, UserRole
from cache import cache_result

class DBOptimizer:
    
    @staticmethod
    def eager_load(cls, *relations):
        def decorator(query_func):
            @wraps(query_func)
            def wrapper(*args, **kwargs):
                return query_func(*args, **kwargs).options(
                    db.joinedload(*relations)
                )
            return wrapper
        return decorator
    
    @staticmethod
    def paginate(query, page=1, per_page=20):
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def optimize_model(model_class):
        @classmethod
        @cache_result(expire=300)
        def get_by_id_cached(cls, id):
            return cls.query.get(id)
        
        @classmethod
        @cache_result(expire=300)
        def get_all_cached(cls):
            return cls.query.all()
        
        @classmethod
        def search(cls, **filters):
            query = cls.query
            for key, value in filters.items():
                if hasattr(cls, key):
                    if isinstance(value, str):
                        query = query.filter(
                            or_(
                                getattr(cls, key).ilike(f'%{value}%')
                            )
                        )
                    else:
                        query = query.filter(getattr(cls, key) == value)
            return query.all()
        
        model_class.get_by_id_cached = get_by_id_cached.__get__(None, cls)
        model_class.get_all_cached = get_all_cached.__get__(None, cls)
        model_class.search = classmethod(search)
        return model_class

DBOptimizer.optimize_model(User)
DBOptimizer.optimize_model(Role)
DBOptimizer.optimize_model(Permission)
