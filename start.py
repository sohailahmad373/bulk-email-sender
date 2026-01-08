#!/usr/bin/env python3
"""
Start script for Railway deployment
Handles PORT environment variable properly
"""
import os
import subprocess
import sys

# Get PORT from environment, default to 8000
port = os.environ.get('PORT', '8000')

# Build gunicorn command
cmd = [
    'gunicorn',
    'app:app',
    '--bind', f'0.0.0.0:{port}',
    '--worker-class', 'gevent',
    '--workers', '1',
    '--worker-connections', '1000',
    '--timeout', '120',
    '--access-logfile', '-',
    '--error-logfile', '-'
]

print(f"Starting gunicorn on port {port}...")
print(f"Command: {' '.join(cmd)}")

# Run gunicorn
sys.exit(subprocess.call(cmd))
