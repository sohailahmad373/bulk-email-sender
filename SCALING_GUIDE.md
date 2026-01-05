# Scaling Guide - Increasing User Capacity

This guide explains how to scale your application from 5 users to 100+ users without changing any code.

## Table of Contents
1. [Understanding Your Current Setup](#understanding-your-current-setup)
2. [Scaling from 5 to 20 Users](#scaling-from-5-to-20-users)
3. [Scaling from 20 to 50 Users](#scaling-from-20-to-50-users)
4. [Scaling from 50 to 100+ Users](#scaling-from-50-to-100-users)
5. [Performance Monitoring](#performance-monitoring)
6. [Troubleshooting](#troubleshooting)

## Understanding Your Current Setup

### Current Configuration (Free Tier)

Your application is currently configured for **5 users maximum** with these settings:

```env
# Database
DB_POOL_MIN=2
DB_POOL_MAX=5

# Long Polling
LONG_POLL_TIMEOUT=60
LONG_POLL_CHECK_INTERVAL=2.0

# Dashboard
DASHBOARD_POLL_TIMEOUT=30
DASHBOARD_POLL_CHECK_INTERVAL=2.0
ENABLE_DASHBOARD_LONGPOLL=False

# Limits
MAX_ACTIVE_USERS=5
MAX_TABS_PER_USER=2
MAX_CAMPAIGNS_PER_USER=1
TAB_IDLE_TIMEOUT=180
```

### What These Settings Mean

- **DB_POOL_MAX=5**: Maximum 5 database connections
- **LONG_POLL_TIMEOUT=60**: Tabs wait 60 seconds for work
- **LONG_POLL_CHECK_INTERVAL=2.0**: Check every 2 seconds (slower)
- **ENABLE_DASHBOARD_LONGPOLL=False**: Dashboard uses manual refresh
- **MAX_ACTIVE_USERS=5**: Hard limit of 5 concurrent users
- **MAX_TABS_PER_USER=2**: Each user can have 2 tabs max

## Scaling from 5 to 20 Users

### Step 1: Upgrade Your Hosting

**Minimum Requirements:**
- **CPU:** 0.5 vCPU (5x current)
- **RAM:** 1GB (2x current)
- **Cost:** ~$7-15/month

**Recommended Platforms:**
- Render: Basic plan
- Railway: Hobby plan
- Heroku: Basic dyno

### Step 2: Update Your `.env` File

Open your `.env` file and change these values:

```env
# Database - Increase connection pool
DB_POOL_MIN=5          # Was: 2
DB_POOL_MAX=20         # Was: 5

# Long Polling - Faster response times
LONG_POLL_TIMEOUT=25           # Was: 60
LONG_POLL_CHECK_INTERVAL=0.5   # Was: 2.0

# Dashboard - Enable real-time updates
DASHBOARD_POLL_TIMEOUT=20              # Was: 30
DASHBOARD_POLL_CHECK_INTERVAL=0.5      # Was: 2.0
ENABLE_DASHBOARD_LONGPOLL=True         # Was: False

# Limits - Allow more users and tabs
MAX_ACTIVE_USERS=20        # Was: 5
MAX_TABS_PER_USER=5        # Was: 2
MAX_CAMPAIGNS_PER_USER=5   # Was: 1
TAB_IDLE_TIMEOUT=300       # Was: 180
```

### Step 3: Restart Your Application

```bash
# If running locally
python app.py

# If using gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# If using waitress
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

### Step 4: Verify the Changes

Check the startup logs:
```
Scalability settings: DB Pool=5-20, LongPoll=25s, Dashboard=Enabled
```

### Expected Performance

- **Users:** 15-20 concurrent
- **Tabs:** 30-40 total
- **Response Time:** 1-2 seconds
- **Dashboard:** Real-time updates
- **Stability:** Good

## Scaling from 20 to 50 Users

### Step 1: Upgrade Your Hosting

**Minimum Requirements:**
- **CPU:** 1 vCPU (10x original)
- **RAM:** 2GB (4x original)
- **Cost:** ~$15-30/month

### Step 2: Update Your `.env` File

```env
# Database - Larger connection pool
DB_POOL_MIN=10         # Was: 5
DB_POOL_MAX=50         # Was: 20

# Long Polling - Keep fast
LONG_POLL_TIMEOUT=25
LONG_POLL_CHECK_INTERVAL=0.5

# Dashboard - Keep enabled
DASHBOARD_POLL_TIMEOUT=20
DASHBOARD_POLL_CHECK_INTERVAL=0.5
ENABLE_DASHBOARD_LONGPOLL=True

# Limits - Increase capacity
MAX_ACTIVE_USERS=50        # Was: 20
MAX_TABS_PER_USER=8        # Was: 5
MAX_CAMPAIGNS_PER_USER=10  # Was: 5
TAB_IDLE_TIMEOUT=300
```

### Step 3: Restart Application

Same as before - just restart with new settings.

### Expected Performance

- **Users:** 40-50 concurrent
- **Tabs:** 80-100 total
- **Response Time:** 1-2 seconds
- **Dashboard:** Real-time updates
- **Stability:** Excellent

## Scaling from 50 to 100+ Users

### Step 1: Upgrade Your Hosting

**Minimum Requirements:**
- **CPU:** 2 vCPU (20x original)
- **RAM:** 4GB (8x original)
- **Cost:** ~$30-60/month

### Step 2: Update Your `.env` File

```env
# Database - Large connection pool
DB_POOL_MIN=20         # Was: 10
DB_POOL_MAX=100        # Was: 50

# Long Polling - Optimize for speed
LONG_POLL_TIMEOUT=20           # Was: 25
LONG_POLL_CHECK_INTERVAL=0.3   # Was: 0.5

# Dashboard - Optimize
DASHBOARD_POLL_TIMEOUT=15              # Was: 20
DASHBOARD_POLL_CHECK_INTERVAL=0.3      # Was: 0.5
ENABLE_DASHBOARD_LONGPOLL=True

# Limits - High capacity
MAX_ACTIVE_USERS=100       # Was: 50
MAX_TABS_PER_USER=10       # Was: 8
MAX_CAMPAIGNS_PER_USER=15  # Was: 10
TAB_IDLE_TIMEOUT=300
```

### Step 3: Consider Load Balancing

For 100+ users, consider:
- Multiple application instances
- Load balancer (nginx, HAProxy)
- Redis for session storage
- Separate database server

### Expected Performance

- **Users:** 80-100+ concurrent
- **Tabs:** 150-200+ total
- **Response Time:** <1 second
- **Dashboard:** Real-time updates
- **Stability:** Excellent

## Performance Monitoring

### Key Metrics to Watch

1. **Memory Usage**
   - Free tier: Should stay under 400MB
   - Paid tier: Should stay under 80% of available RAM

2. **CPU Usage**
   - Free tier: Will be at 100% often (normal)
   - Paid tier: Should stay under 70%

3. **Database Connections**
   - Should not exceed `DB_POOL_MAX`
   - Check logs for "connection pool exhausted"

4. **Response Times**
   - Tab registration: <2 seconds
   - Dashboard load: <3 seconds
   - Campaign creation: <2 seconds

### Monitoring Commands

**Check memory usage:**
```bash
# Linux/Mac
free -h

# Check app memory
ps aux | grep python
```

**Check database connections:**
```sql
SELECT count(*) FROM pg_stat_activity;
```

**Check application logs:**
```bash
# Look for errors
grep -i error app.log

# Look for slow queries
grep -i "slow" app.log
```

## Troubleshooting

### Problem: Application Crashes with OOM (Out of Memory)

**Symptoms:**
- App restarts frequently
- "Out of memory" errors in logs
- Tabs disconnect randomly

**Solution:**
1. Reduce `MAX_ACTIVE_USERS` by 20%
2. Reduce `MAX_TABS_PER_USER` by 1-2
3. Increase `TAB_IDLE_TIMEOUT` to disconnect idle tabs faster
4. Or upgrade hosting tier

### Problem: Slow Response Times

**Symptoms:**
- Tabs take 5+ seconds to connect
- Dashboard freezes
- Campaigns slow to start

**Solution:**
1. Increase `LONG_POLL_CHECK_INTERVAL` (check less often)
2. Increase `DASHBOARD_POLL_CHECK_INTERVAL`
3. Disable dashboard long-polling: `ENABLE_DASHBOARD_LONGPOLL=False`
4. Or upgrade hosting tier

### Problem: Database Connection Errors

**Symptoms:**
- "Connection pool exhausted" in logs
- "Too many connections" errors
- Random failures

**Solution:**
1. Reduce `DB_POOL_MAX` by 20%
2. Reduce `MAX_ACTIVE_USERS`
3. Or upgrade database tier

### Problem: Tabs Disconnect Frequently

**Symptoms:**
- Tabs show as offline
- Need to re-register often
- "Tab not found" errors

**Solution:**
1. Increase `LONG_POLL_TIMEOUT` (tabs wait longer)
2. Increase `TAB_IDLE_TIMEOUT` (don't disconnect as quickly)
3. Reduce `LONG_POLL_CHECK_INTERVAL` (check more often)

## Quick Reference Table

| Users | CPU | RAM | DB Pool | Poll Timeout | Check Interval | Dashboard LP |
|-------|-----|-----|---------|--------------|----------------|--------------|
| 5 | 0.1 | 512MB | 2-5 | 60s | 2.0s | Disabled |
| 20 | 0.5 | 1GB | 5-20 | 25s | 0.5s | Enabled |
| 50 | 1.0 | 2GB | 10-50 | 25s | 0.5s | Enabled |
| 100+ | 2.0 | 4GB | 20-100 | 20s | 0.3s | Enabled |

## Best Practices

1. **Scale Gradually**
   - Don't jump from 5 to 100 users immediately
   - Test each tier before scaling further

2. **Monitor First**
   - Watch metrics for 24-48 hours after scaling
   - Adjust settings based on actual usage

3. **Keep Backups**
   - Backup your `.env` file before changes
   - Keep database backups

4. **Test Before Production**
   - Test new settings in staging environment
   - Verify performance with load testing

5. **Document Changes**
   - Note when you scaled and why
   - Track performance improvements

## Getting Help

If you encounter issues:

1. Check application logs for errors
2. Verify `.env` settings match your tier
3. Monitor resource usage (CPU/RAM/DB)
4. Review this guide for troubleshooting steps
5. Consider rolling back to previous settings

## Summary

**To scale your application:**
1. Upgrade hosting tier (more CPU/RAM)
2. Update `.env` file with new limits
3. Restart application
4. Monitor performance
5. Adjust as needed

**No code changes required!** The application automatically adapts to your configuration.
