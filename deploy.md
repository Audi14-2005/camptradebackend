# Deployment Guide

## Prerequisites
- Python 3.11+
- pip
- Git

## Local Development

### 1. Clone and Setup
```bash
git clone <repository-url>
cd django-recommendation-api
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Variables
Create a `.env` file:
```env
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
SUPABASE_URL=https://byeefyogeusvnophzoph.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

### 5. Run Migrations
```bash
python manage.py migrate
```

### 6. Start Development Server
```bash
python manage.py runserver
```

## Production Deployment

### Direct Gunicorn

#### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 2. Set Environment Variables
```bash
export DEBUG=False
export SECRET_KEY=your-production-secret-key
export ALLOWED_HOSTS=your-domain.com,www.your-domain.com
export SUPABASE_URL=https://byeefyogeusvnophzoph.supabase.co
export SUPABASE_ANON_KEY=your-anon-key
export SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

#### 3. Run Migrations and Collect Static Files
```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

#### 4. Start Gunicorn
```bash
# Using config file
gunicorn --config gunicorn.conf.py myproject.wsgi:application

# Or using start script
# Linux/Mac
chmod +x start_server.sh
./start_server.sh

# Windows
start_server.bat
```

## Cloud Deployment

### Render Deployment

#### 1. Connect Repository
1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Select the repository and branch

#### 2. Configure Build Settings
- **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- **Start Command**: `gunicorn --config gunicorn.conf.py myproject.wsgi:application`
- **Python Version**: 3.11

#### 3. Environment Variables
Set these in Render dashboard:
```
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=your-render-app.onrender.com
SUPABASE_URL=https://byeefyogeusvnophzoph.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

#### 4. Deploy
1. Click "Create Web Service"
2. Render will automatically build and deploy your application
3. Your app will be available at `https://your-app-name.onrender.com`

### Heroku (Alternative)
1. Create `Procfile`:
```
web: gunicorn --config gunicorn.conf.py myproject.wsgi:application
```

2. Deploy:
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEBUG` | Debug mode | `False` |
| `SECRET_KEY` | Django secret key | Required |
| `ALLOWED_HOSTS` | Allowed hosts (comma-separated) | `localhost,127.0.0.1` |
| `SUPABASE_URL` | Supabase project URL | Required |
| `SUPABASE_ANON_KEY` | Supabase anonymous key | Required |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key | Required |

## API Endpoints

- `GET /` - Homepage
- `GET /api/{user_id}/` - User recommendations
- `GET /api/{item_id}/{timestamp}/` - Price prediction

## Monitoring

### Health Check
```bash
curl http://localhost:8000/api/1/
```

### Logs
```bash
# Gunicorn logs
tail -f /var/log/gunicorn.log

# Render logs (check in Render dashboard)
# Or for local development
python manage.py runserver --verbosity=2
```

## Security Considerations

1. **Change SECRET_KEY** in production
2. **Set DEBUG=False** in production
3. **Use HTTPS** in production
4. **Restrict ALLOWED_HOSTS** to your domain
5. **Use environment variables** for sensitive data
6. **Regular security updates**

## Performance Optimization

1. **Enable caching** (Redis/Memcached)
2. **Use CDN** for static files
3. **Database optimization**
4. **Load balancing** for high traffic
5. **Monitor resource usage**
