import pickle
import hashlib
import json
from functools import wraps
from redis import Redis
from config import Config

class RedisCache:
    def __init__(self):
        self.redis_client = Redis.from_url(Config.REDIS_URL)
    
    def get(self, key, default=None):
        value = self.redis_client.get(key)
        return pickle.loads(value) if value else default
    
    def set(self, key, value, expire=None):
        serialized = pickle.dumps(value)
        if expire:
            self.redis_client.setex(key, expire, serialized)
        else:
            self.redis_client.set(key, serialized)
    
    def delete(self, key):
        return self.redis_client.delete(key)
    
    def delete_pattern(self, pattern):
        keys = self.redis_client.keys(pattern)
        if keys:
            return self.redis_client.delete(*keys)
        return 0
    
    def exists(self, key):
        return self.redis_client.exists(key)
    
    def clear_all(self):
        return self.redis_client.flushdb()

cache = RedisCache()

def generate_cache_key(prefix, *args, **kwargs):
    key_parts = [prefix]
    for arg in args:
        if isinstance(arg, (dict, list)):
            key_parts.append(json.dumps(arg, sort_keys=True))
        else:
            key_parts.append(str(arg))
    for k in sorted(kwargs.keys()):
        v = kwargs[k]
        if isinstance(v, (dict, list)):
            key_parts.append(json.dumps(v, sort_keys=True))
        else:
            key_parts.append(f"{k}:{v}")
    key_string = ":".join(key_parts)
    return hashlib.md5(key_string.encode()).hexdigest()

def cache_result(expire=300, key_prefix='cache'):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = generate_cache_key(key_prefix, func.__name__, *args, **kwargs)
            cached = cache.get(cache_key)
            if cached is not None:
                return cached
            
            result = func(*args, **kwargs)
            cache.set(cache_key, result, expire)
            return result
        return wrapper
    return decorator

def cache_file_operation(operation_type):
    def decorator(func):
        @wraps(func)
        def wrapper(file_path, *args, **kwargs):
            file_hash = generate_file_hash(file_path)
            cache_key = f"file:{operation_type}:{file_hash}"
            
            cached = cache.get(cache_key)
            if cached:
                return cached
            
            result = func(file_path, *args, **kwargs)
            cache.set(cache_key, result, expire=3600)
            return result
        return wrapper
    return decorator

def generate_file_hash(file_path):
    import os
    stat = os.stat(file_path)
    return hashlib.md5(f"{file_path}:{stat.st_size}:{stat.st_mtime}".encode()).hexdigest()

def invalidate_file_cache(file_path):
    import os
    file_hash = generate_file_hash(file_path)
    patterns = [f"file:*:{file_hash}", f"file:{file_hash}:*"]
    for pattern in patterns:
        cache.delete_pattern(pattern)
