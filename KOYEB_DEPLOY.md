# Deploy to Koyeb (Free - No Sleep!)

## Quick Deploy (5 minutes)

### Step 1: Connect GitHub
1. Go to https://app.koyeb.com/apps
2. Click **"Create App"**
3. Select **"GitHub"** as deployment method
4. Authorize Koyeb to access your GitHub
5. Select repository: **sohailahmad373/bulk-email-sender**
6. Branch: **main**

### Step 2: Configure Build
- **Builder**: Docker (auto-detected) or Buildpack
- **Build command**: `pip install -r requirements.txt`
- **Run command**: `python app.py`
- **Port**: `5000`

### Step 3: Set Environment Variables

Click **"Add Environment Variable"** for each:

```
DATABASE_URL = your_supabase_connection_string
JWT_SECRET_KEY = (generate random 32 chars)
SESSION_SECRET_KEY = (generate random 32 chars)
HOST = 0.0.0.0
PORT = 5000
DEBUG = False
DB_POOL_MIN = 2
DB_POOL_MAX = 5
LONG_POLL_TIMEOUT = 60
LONG_POLL_CHECK_INTERVAL = 2.0
DASHBOARD_POLL_TIMEOUT = 30
DASHBOARD_POLL_CHECK_INTERVAL = 2.0
TAB_IDLE_TIMEOUT = 180
MAX_TABS_PER_USER = 2
MAX_ACTIVE_USERS = 5
MAX_CAMPAIGNS_PER_USER = 1
ENABLE_DASHBOARD_LONGPOLL = False
```

**Generate secrets:**
```powershell
# Run this to generate random secrets
-join ((65..90) + (97..122) + (48..57) | Get-Random -Count 32 | ForEach-Object {[char]$_})
```

### Step 4: Deploy
1. Click **"Deploy"**
2. Wait 2-3 minutes for build
3. Your app will be at: `https://bulk-email-sender-[your-username].koyeb.app`

### Step 5: Run Migrations
Once deployed, run migrations via Koyeb shell:
1. Go to your app → **"Shell"** tab
2. Run:
```bash
python migrations/run_migration.py
python init_superuser.py
```

## Your Supabase Connection String

Format:
```
postgresql://postgres.[project-ref]:[password]@aws-0-[region].pooler.supabase.com:6543/postgres
```

Get it from: https://supabase.com/dashboard/project/[your-project]/settings/database

## Advantages of Koyeb Free:
✓ No sleep (24/7 uptime)
✓ Instant cold starts
✓ 512MB RAM
✓ 100GB bandwidth/month
✓ Global CDN
✓ Auto-deploy on git push
✓ Free SSL certificate

## Limitations:
- 5-10 tabs max on free tier
- Shared CPU (0.1 vCPU)
- For 100+ tabs, upgrade to Starter ($5.50/month)

## After Deployment:
1. Visit your app URL
2. Login with superuser credentials
3. Create normal users
4. Test with Gmail tabs

## Troubleshooting:

**Build fails:**
- Check logs in Koyeb dashboard
- Verify requirements.txt is correct

**Database connection fails:**
- Verify DATABASE_URL is correct
- Check Supabase allows connections from Koyeb IPs

**App crashes:**
- Check environment variables are set
- View logs in Koyeb dashboard
