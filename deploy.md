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

### Option 1: Direct Gunicorn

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

### Option 2: Docker

#### 1. Build and Run
```bash
# Build image
docker build -t django-recommendation-api .

# Run container
docker run -p 8000:8000 \
  -e DEBUG=False \
  -e SECRET_KEY=your-secret-key \
  -e ALLOWED_HOSTS=your-domain.com \
  -e SUPABASE_URL=https://byeefyogeusvnophzoph.supabase.co \
  -e SUPABASE_ANON_KEY=your-anon-key \
  -e SUPABASE_SERVICE_ROLE_KEY=your-service-role-key \
  django-recommendation-api
```

#### 2. Using Docker Compose
```bash
# Update environment variables in docker-compose.yml
docker-compose up -d
```

## Cloud Deployment

### Heroku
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

### DigitalOcean App Platform
1. Connect GitHub repository
2. Set environment variables
3. Deploy

### AWS/GCP/Azure
1. Use Docker deployment
2. Set up load balancer
3. Configure SSL certificates
4. Set up monitoring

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

# Docker logs
docker logs <container-id>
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
