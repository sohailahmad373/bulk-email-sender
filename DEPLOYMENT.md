# Deployment Guide

## Scalable Architecture

This application is designed to scale from free tier (5 users) to paid tiers (100+ users) **without code changes**. Simply adjust environment variables based on your deployment tier.

## Quick Start

### 1. Configure Environment

Copy `.env.example` to `.env` and adjust settings for your tier:

```bash
cp .env.example .env
```

**For FREE TIER (0.1 vCPU, 512MB):**
```env
DB_POOL_MIN=2
DB_POOL_MAX=5
LONG_POLL_TIMEOUT=60
LONG_POLL_CHECK_INTERVAL=2.0
DASHBOARD_POLL_TIMEOUT=30
DASHBOARD_POLL_CHECK_INTERVAL=2.0
MAX_TABS_PER_USER=2
MAX_ACTIVE_USERS=5
ENABLE_DASHBOARD_LONGPOLL=False
```

**For PAID TIER (0.5+ vCPU, 1GB+):**
```env
DB_POOL_MIN=5
DB_POOL_MAX=20
LONG_POLL_TIMEOUT=25
LONG_POLL_CHECK_INTERVAL=0.5
DASHBOARD_POLL_TIMEOUT=20
DASHBOARD_POLL_CHECK_INTERVAL=0.5
MAX_TABS_PER_USER=10
MAX_ACTIVE_USERS=100
ENABLE_DASHBOARD_LONGPOLL=True
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize Database

```bash
# Run migrations (if needed)
python migrations/run_migration.py migrations/003_minimal_schema.sql

# Create superuser
python init_superuser.py

# Initialize injector template
python init_injector_longpoll.py
```

### 4. Start Application

**Development:**
```bash
python app.py
```

**Production (recommended):**
```bash
# Using gunicorn (Linux/Mac)
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using waitress (Windows)
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

## Scaling Guide

### When to Upgrade

**Upgrade from FREE to BASIC PAID when:**
- You have more than 5 active users
- Tabs frequently disconnect
- Dashboard is slow to update
- You see OOM (Out of Memory) errors

**Upgrade from BASIC to STANDARD when:**
- You have more than 20 active users
- Response times exceed 2-3 seconds
- Database connection pool exhaustion

### How to Scale

1. **Upgrade your hosting tier** (more CPU/RAM)
2. **Update `.env` file** with new settings
3. **Restart application** - that's it!

No code changes needed. The application automatically uses the new settings.

## Configuration Reference

### Database Pool Settings

| Setting | Free Tier | Paid Tier | Description |
|---------|-----------|-----------|-------------|
| `DB_POOL_MIN` | 2 | 5-10 | Minimum connections |
| `DB_POOL_MAX` | 5 | 20-50 | Maximum connections |

### Long Polling Settings

| Setting | Free Tier | Paid Tier | Description |
|---------|-----------|-----------|-------------|
| `LONG_POLL_TIMEOUT` | 60 | 25 | Tab poll timeout (seconds) |
| `LONG_POLL_CHECK_INTERVAL` | 2.0 | 0.5 | Check frequency (seconds) |
| `DASHBOARD_POLL_TIMEOUT` | 30 | 20 | Dashboard poll timeout |
| `DASHBOARD_POLL_CHECK_INTERVAL` | 2.0 | 0.5 | Dashboard check frequency |

### User Limits

| Setting | Free Tier | Paid Tier | Description |
|---------|-----------|-----------|-------------|
| `MAX_TABS_PER_USER` | 2 | 10+ | Tabs per user |
| `MAX_ACTIVE_USERS` | 5 | 100+ | Concurrent users |
| `MAX_CAMPAIGNS_PER_USER` | 1 | 10+ | Campaigns per user |

### Performance Settings

| Setting | Free Tier | Paid Tier | Description |
|---------|-----------|-----------|-------------|
| `ENABLE_DASHBOARD_LONGPOLL` | False | True | Real-time dashboard updates |
| `TAB_IDLE_TIMEOUT` | 180 | 300 | Auto-disconnect idle tabs (seconds) |

## Monitoring

### Check Current Settings

The application logs its configuration on startup:

```
Scalability settings: DB Pool=2-5, LongPoll=60s, Dashboard=Disabled
```

### Performance Indicators

**Good Performance:**
- Tabs connect within 1-2 seconds
- Dashboard updates within 1-2 seconds
- No connection errors

**Poor Performance (need to upgrade):**
- Tabs take 5+ seconds to connect
- Frequent disconnects
- Dashboard freezes
- OOM errors in logs

## Troubleshooting

### Out of Memory Errors

**Solution:** Reduce limits or upgrade tier
```env
MAX_ACTIVE_USERS=3
MAX_TABS_PER_USER=1
ENABLE_DASHBOARD_LONGPOLL=False
```

### Connection Pool Exhausted

**Solution:** Reduce pool size or upgrade tier
```env
DB_POOL_MAX=3
```

### Slow Response Times

**Solution:** Increase check intervals or upgrade tier
```env
LONG_POLL_CHECK_INTERVAL=3.0
DASHBOARD_POLL_CHECK_INTERVAL=3.0
```

## Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Use strong random values for `JWT_SECRET_KEY` and `SESSION_SECRET_KEY`
- [ ] Configure appropriate tier settings in `.env`
- [ ] Use production WSGI server (gunicorn/waitress)
- [ ] Set up database backups
- [ ] Monitor memory and CPU usage
- [ ] Test with expected user load

## Support

For issues or questions about scaling, check the logs for configuration details and performance indicators.
