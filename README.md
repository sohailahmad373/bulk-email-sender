# Gmail Bulk Email Sender

A scalable, multi-tier email campaign management system that automates Gmail sending through browser tabs. Designed to scale from free tier (5 users) to enterprise (100+ users) without code changes.

## Features

- **Multi-User System** - Superuser, Admin, and Normal user roles
- **Browser-Based Automation** - Uses Gmail tabs via console injection
- **Long Polling Architecture** - Efficient real-time communication
- **Campaign Management** - Create, pause, resume, and monitor campaigns
- **In-Memory Processing** - Fast campaign execution
- **Scalable Configuration** - Adjust limits via environment variables
- **Code Obfuscation** - Protected injector code
- **Duplicate Detection** - Automatic email deduplication

## Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Browser   │◄───────►│  Flask App   │◄───────►│  PostgreSQL │
│ (Gmail Tabs)│         │ (Long Poll)  │         │  (Supabase) │
└─────────────┘         └──────────────┘         └─────────────┘
      │                        │
      │                        │
      ▼                        ▼
  Injector Code          Campaign Manager
  (Obfuscated)          (In-Memory)
```

## Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL database (Supabase recommended)
- Gmail accounts for sending

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd <repo-name>
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

4. **Initialize database**
```bash
# Run migration
python migrations/run_migration.py migrations/003_minimal_schema.sql

# Create superuser
python init_superuser.py

# Initialize injector template
python init_injector_longpoll.py
```

5. **Start application**
```bash
python app.py
```

6. **Access dashboard**
```
http://localhost:5000
```

## Deployment Tiers

### Free Tier (0.1 vCPU, 512MB RAM)
- **Users:** 3-5
- **Tabs:** 6-10 total
- **Performance:** Slow but functional
- **Configuration:** See `.env.example` (FREE TIER section)

### Basic Paid (0.5 vCPU, 1GB RAM)
- **Users:** 15-20
- **Tabs:** 30-40 total
- **Performance:** Good
- **Configuration:** See `.env.example` (PAID TIER section)

### Standard Paid (1+ vCPU, 2GB+ RAM)
- **Users:** 50-100+
- **Tabs:** 100+ total
- **Performance:** Excellent
- **Configuration:** Increase limits in `.env`

## Scaling Instructions

### Current Setup (Free Tier - 5 Users)

Your `.env` should have:
```env
DB_POOL_MIN=2
DB_POOL_MAX=5
LONG_POLL_TIMEOUT=60
LONG_POLL_CHECK_INTERVAL=2.0
MAX_ACTIVE_USERS=5
MAX_TABS_PER_USER=2
ENABLE_DASHBOARD_LONGPOLL=False
```

### Scaling to 20 Users

1. **Upgrade hosting tier** to 0.5 vCPU, 1GB RAM minimum

2. **Update `.env`:**
```env
DB_POOL_MIN=5
DB_POOL_MAX=20
LONG_POLL_TIMEOUT=25
LONG_POLL_CHECK_INTERVAL=0.5
MAX_ACTIVE_USERS=20
MAX_TABS_PER_USER=5
ENABLE_DASHBOARD_LONGPOLL=True
```

3. **Restart application** - that's it!

### Scaling to 50+ Users

1. **Upgrade hosting tier** to 1 vCPU, 2GB RAM minimum

2. **Update `.env`:**
```env
DB_POOL_MIN=10
DB_POOL_MAX=50
LONG_POLL_TIMEOUT=25
LONG_POLL_CHECK_INTERVAL=0.5
MAX_ACTIVE_USERS=100
MAX_TABS_PER_USER=10
ENABLE_DASHBOARD_LONGPOLL=True
```

3. **Restart application**

### Scaling to 100+ Users

1. **Upgrade hosting tier** to 2+ vCPU, 4GB+ RAM

2. **Update `.env`:**
```env
DB_POOL_MIN=20
DB_POOL_MAX=100
LONG_POLL_TIMEOUT=20
LONG_POLL_CHECK_INTERVAL=0.3
MAX_ACTIVE_USERS=200
MAX_TABS_PER_USER=15
ENABLE_DASHBOARD_LONGPOLL=True
```

3. **Consider load balancing** for 200+ users

## Configuration Reference

### Environment Variables

| Variable | Description | Free Tier | Paid Tier |
|----------|-------------|-----------|-----------|
| `DB_POOL_MIN` | Min database connections | 2 | 5-20 |
| `DB_POOL_MAX` | Max database connections | 5 | 20-100 |
| `LONG_POLL_TIMEOUT` | Tab poll timeout (seconds) | 60 | 25 |
| `LONG_POLL_CHECK_INTERVAL` | Check frequency (seconds) | 2.0 | 0.5 |
| `DASHBOARD_POLL_TIMEOUT` | Dashboard timeout (seconds) | 30 | 20 |
| `DASHBOARD_POLL_CHECK_INTERVAL` | Dashboard check (seconds) | 2.0 | 0.5 |
| `MAX_ACTIVE_USERS` | Concurrent users | 5 | 100+ |
| `MAX_TABS_PER_USER` | Tabs per user | 2 | 10+ |
| `MAX_CAMPAIGNS_PER_USER` | Campaigns per user | 1 | 10+ |
| `ENABLE_DASHBOARD_LONGPOLL` | Real-time updates | False | True |
| `TAB_IDLE_TIMEOUT` | Auto-disconnect (seconds) | 180 | 300 |

## User Roles

### Superuser
- Full system access
- Manage all users
- View all campaigns
- Update injector template

### Admin
- Manage normal users
- View all campaigns
- Cannot modify system settings

### Normal User
- Create campaigns
- Manage own tabs
- View own campaigns only

## Usage

### For Normal Users

1. **Login** to dashboard
2. **Copy injector code** from dashboard
3. **Open Gmail** in browser tabs (2-10 tabs recommended)
4. **Paste code** in browser console (F12)
5. **Create campaign** in dashboard
6. **Monitor progress** in real-time

### For Admins

1. **Create users** via dashboard
2. **Monitor all campaigns**
3. **Manage user accounts**

### For Superusers

1. **All admin features**
2. **Update injector template** if needed
3. **System configuration**

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/me` - Get current user

### Users (Admin/Superuser)
- `GET /api/users` - List users
- `POST /api/users` - Create user
- `PUT /api/users/:id` - Update user
- `DELETE /api/users/:id` - Delete user

### Campaigns
- `GET /api/campaigns` - List campaigns
- `POST /api/campaigns` - Create campaign
- `DELETE /api/campaigns/:id` - Delete campaign
- `POST /api/campaigns/:id/pause` - Pause campaign
- `POST /api/campaigns/:id/resume` - Resume campaign

### Tabs
- `POST /api/tabs/register-http` - Register tab
- `GET /api/tabs/:id/long-poll` - Long poll for work
- `GET /api/tabs` - List tabs
- `DELETE /api/tabs/:id` - Remove tab

## Database Schema

### Tables
- `users` - User accounts and authentication
- `injector_code` - Injector template (obfuscated)

### In-Memory
- `campaigns` - Active campaigns (not persisted)
- `tabs` - Connected browser tabs (not persisted)

## Security

- **JWT Authentication** - Secure session management
- **Password Hashing** - bcrypt encryption
- **Role-Based Access** - Granular permissions
- **Code Obfuscation** - Protected injector code
- **Environment Variables** - Sensitive data in `.env`

## Monitoring

### Application Logs

The app logs configuration on startup:
```
Scalability settings: DB Pool=2-5, LongPoll=60s, Dashboard=Disabled
```

### Performance Indicators

**Good Performance:**
- Tabs connect in 1-2 seconds
- Dashboard updates in 1-2 seconds
- No connection errors

**Need to Scale:**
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
```

### Connection Pool Exhausted
**Solution:** Reduce pool or upgrade tier
```env
DB_POOL_MAX=3
```

### Slow Response Times
**Solution:** Increase intervals or upgrade tier
```env
LONG_POLL_CHECK_INTERVAL=3.0
```

### Tabs Not Connecting
**Solution:** Check injector code is up to date
```bash
python init_injector_longpoll.py
```

## Development

### Project Structure
```
.
├── app.py                  # Main Flask application
├── auth.py                 # Authentication & JWT
├── campaign_manager.py     # Campaign logic (in-memory)
├── config.py              # Configuration (scalable)
├── data_store.py          # Tab management (in-memory)
├── database_manager.py    # PostgreSQL connection pool
├── decorators.py          # Auth decorators
├── injector_manager.py    # Injector code management
├── obfuscator_advanced.py # Code obfuscation
├── user_manager.py        # User CRUD operations
├── init_injector_longpoll.py  # Initialize injector
├── init_superuser.py      # Create superuser
├── migrations/            # Database migrations
├── templates/             # HTML templates
├── static/               # CSS files
└── requirements.txt      # Python dependencies
```

### Adding New Features

1. Update code as needed
2. Test locally
3. Deploy without changing `.env` settings
4. Monitor performance

### Updating Injector Code

1. Edit `init_injector_longpoll.py`
2. Run `python init_injector_longpoll.py`
3. Users get new code on next login

## Production Deployment

### Recommended Hosting
- **Render** - Easy deployment, good scaling
- **Railway** - Simple setup, auto-scaling
- **Heroku** - Established platform
- **DigitalOcean** - Full control

### Production Checklist
- [ ] Set `DEBUG=False`
- [ ] Use strong `JWT_SECRET_KEY` and `SESSION_SECRET_KEY`
- [ ] Configure appropriate tier settings
- [ ] Use production WSGI server (gunicorn/waitress)
- [ ] Set up database backups
- [ ] Monitor memory and CPU usage
- [ ] Test with expected user load
- [ ] Set up error logging
- [ ] Configure HTTPS

### Using Gunicorn (Linux/Mac)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Waitress (Windows)
```bash
pip install waitress
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

## License

Proprietary - All rights reserved

## Support

For issues or questions:
1. Check `DEPLOYMENT.md` for detailed scaling guide
2. Review logs for configuration details
3. Verify `.env` settings match your tier
4. Monitor resource usage (CPU/RAM)

## Changelog

### v1.0.0
- Initial release
- Scalable architecture
- Multi-user support
- Long polling implementation
- Code obfuscation
- In-memory campaigns
- Duplicate detection
