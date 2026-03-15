# Gunicorn configuration file for StockStar Backend

# Server socket
bind = "127.0.0.1:8000"
backlog = 2048

# Worker processes
workers = 4  # (2 x CPU cores) + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Logging
accesslog = "-"  # Log to stdout
errorlog = "-"   # Log to stderr
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = "stockstar_backend"

# Server mechanics
daemon = False  # Run in foreground (systemd will handle daemonization)
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (handled by Cloudflare)
# Not needed since Cloudflare tunnel handles HTTPS

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190
