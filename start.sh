#!/bin/bash
# Koyeb startup script - Single worker for in-memory data consistency
exec gunicorn app:app --bind 0.0.0.0:${PORT:-8000} --workers 1 --threads 8 --timeout 120 --access-logfile - --error-logfile -
