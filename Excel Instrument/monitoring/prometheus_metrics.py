from prometheus_client import Counter, Gauge, Histogram, Info, generate_latest
from functools import wraps
from flask import Flask, request, Response
import time

EXCEL_FILE_PROCESSED = Counter(
    'excel_file_processed_total',
    'Total number of Excel files processed',
    ['operation_type', 'status']
)

PROCESSING_DURATION = Histogram(
    'excel_processing_duration_seconds',
    'Excel processing duration in seconds',
    ['operation_type']
)

ACTIVE_USERS = Gauge(
    'excel_active_users',
    'Number of active users'
)

REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

ERROR_COUNT = Counter(
    'excel_errors_total',
    'Total errors occurred',
    ['error_type']
)

CACHE_HIT_RATE = Gauge(
    'redis_cache_hit_rate',
    'Redis cache hit rate percentage'
)

SYSTEM_INFO = Info(
    'excel_system_info',
    'System information'
)

def track_request_metrics(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = f(*args, **kwargs)
            status = getattr(result, 'status_code', 200)
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.path,
                status=status
            ).inc()
            return result
        except Exception as e:
            ERROR_COUNT.labels(error_type=type(e).__name__).inc()
            raise
        finally:
            duration = time.time() - start_time
            PROCESSING_DURATION.labels(
                operation_type=request.path.split('/')[-1] if request.path else 'unknown'
            ).observe(duration)
    return wrapper

def track_excel_operation(operation_type):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                result = f(*args, **kwargs)
                EXCEL_FILE_PROCESSED.labels(
                    operation_type=operation_type,
                    status='success'
                ).inc()
                return result
            except Exception as e:
                EXCEL_FILE_PROCESSED.labels(
                    operation_type=operation_type,
                    status='failed'
                ).inc()
                raise
        return wrapper
    return decorator

def setup_metrics(app: Flask):
    @app.route('/metrics', methods=['GET'])
    def metrics():
        return Response(generate_latest(), mimetype='text/plain')
    
    @app.route('/health', methods=['GET'])
    def health_check():
        return {'status': 'healthy', 'service': 'Excel工具箱服务'}, 200
    
    SYSTEM_INFO.info({
        'version': '2.7.10',
        'environment': 'production'
    })
    
    return app
