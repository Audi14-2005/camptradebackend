# Gunicorn configuration file
import multiprocessing

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes - reduced for Render's memory constraints
workers = 1  # Single worker to avoid memory issues
worker_class = "sync"
worker_connections = 1000
timeout = 120  # Increased timeout for ML model loading
keepalive = 2

# Restart workers after this many requests, to prevent memory leaks
max_requests = 100  # Reduced to restart more frequently
max_requests_jitter = 10

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = "django_recommendation_api"

# Server mechanics
daemon = False
pidfile = "/tmp/gunicorn.pid"
user = None
group = None
tmp_upload_dir = None

# SSL (uncomment if using HTTPS)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"

# Preload app for better performance - disabled to reduce memory usage
preload_app = False

# Worker timeout for long-running requests
worker_tmp_dir = "/dev/shm"

# Graceful timeout
graceful_timeout = 30
