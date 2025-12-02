
#!/usr/bin/env bash
set -e
: "${PORT:=10000}"
# Wait for DB if using postgres (optional) - simple loop could be added here
exec gunicorn -w 4 -k gthread --threads 4 --bind 0.0.0.0:${PORT} --log-level info --timeout 60 app:app
