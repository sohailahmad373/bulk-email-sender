# Deploy Without GitHub

GitHub is down? No problem! Here are alternative deployment methods.

## Option 1: Render (Recommended - Easiest)

### Via Web Dashboard (No CLI needed)
1. Go to https://render.com
2. Sign up/login
3. Click "New +" → "Web Service"
4. Choose "Deploy from Git" → Skip (we'll upload manually)
5. OR use "Deploy from local directory":
   - Install Render CLI: `npm install -g @render/cli`
   - Login: `render login`
   - Deploy: `render deploy`

### Create render.yaml (already configured)
```yaml
services:
  - type: web
    name: bulk-email-sender
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python app.py
    envVars:
      - key: DATABASE_URL
        sync: false
      - key: JWT_SECRET_KEY
        generateValue: true
      - key: SESSION_SECRET_KEY
        generateValue: true
```

## Option 2: Railway

### Via CLI
```powershell
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Add environment variables
railway variables set DATABASE_URL="your-supabase-url"
railway variables set JWT_SECRET_KEY="your-secret-key"
railway variables set SESSION_SECRET_KEY="your-session-key"

# Deploy
railway up
```

### Via Web Dashboard
1. Go to https://railway.app
2. Click "New Project" → "Deploy from local directory"
3. Upload your project folder
4. Add environment variables in Settings
5. Deploy

## Option 3: Fly.io

### Via CLI
```powershell
# Install Fly CLI
powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"

# Login
fly auth login

# Launch (creates fly.toml)
fly launch

# Set secrets
fly secrets set DATABASE_URL="your-supabase-url"
fly secrets set JWT_SECRET_KEY="your-secret-key"
fly secrets set SESSION_SECRET_KEY="your-session-key"

# Deploy
fly deploy
```

## Option 4: Heroku

### Via CLI
```powershell
# Install Heroku CLI
# Download from: https://devcenter.heroku.com/articles/heroku-cli

# Login
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL (or use Supabase)
heroku addons:create heroku-postgresql:mini

# Set environment variables
heroku config:set JWT_SECRET_KEY="your-secret-key"
heroku config:set SESSION_SECRET_KEY="your-session-key"
heroku config:set DATABASE_URL="your-supabase-url"

# Deploy
git push heroku master
```

## Option 5: PythonAnywhere

### Via Web Interface
1. Go to https://www.pythonanywhere.com
2. Sign up for free account
3. Go to "Web" tab → "Add a new web app"
4. Choose Flask
5. Upload files via "Files" tab
6. Configure environment variables in web app settings
7. Reload web app

## Option 6: DigitalOcean App Platform

### Via Web Dashboard
1. Go to https://cloud.digitalocean.com/apps
2. Click "Create App"
3. Choose "Upload your code"
4. Upload project as ZIP
5. Configure environment variables
6. Deploy

## Option 7: Vercel (Serverless)

```powershell
# Install Vercel CLI
npm install -g vercel

# Login
vercel login

# Deploy
vercel

# Add environment variables via dashboard
```

## Required Environment Variables

For ALL platforms, you need to set:

```
DATABASE_URL=postgresql://user:password@host:port/database
JWT_SECRET_KEY=your-super-secret-jwt-key
SESSION_SECRET_KEY=your-super-secret-session-key
HOST=0.0.0.0
PORT=5000
DEBUG=False

# Scalability settings (adjust based on tier)
DB_POOL_MIN=2
DB_POOL_MAX=5
LONG_POLL_TIMEOUT=60
LONG_POLL_CHECK_INTERVAL=2.0
ENABLE_DASHBOARD_LONGPOLL=False
```

## Generate Secret Keys

```powershell
# Generate random secret keys
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Run this twice to get two different keys for JWT_SECRET_KEY and SESSION_SECRET_KEY.

## After Deployment

1. Run database migrations:
   ```powershell
   python migrations/run_migration.py
   ```

2. Create superuser:
   ```powershell
   python init_superuser.py
   ```

3. Test the deployment:
   - Visit your app URL
   - Login with superuser credentials
   - Create a normal user
   - Test injector code generation

## When GitHub Comes Back

```powershell
# Create repo on GitHub
# Then push your local commits
git remote add origin https://github.com/yourusername/your-repo.git
git branch -M main
git push -u origin main
```

## Troubleshooting

### Port Issues
Some platforms require specific ports. Update in .env:
```
PORT=8080  # or whatever the platform requires
```

### Database Connection
Make sure your DATABASE_URL includes all parameters:
```
postgresql://user:password@host:port/database?sslmode=require
```

### Memory Issues (Free Tier)
Use FREE TIER settings from .env.example:
```
DB_POOL_MIN=2
DB_POOL_MAX=5
ENABLE_DASHBOARD_LONGPOLL=False
```
