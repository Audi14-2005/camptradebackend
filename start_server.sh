#!/bin/bash

# Start script for production deployment
echo "Starting Django Recommendation API..."

# Set environment variables
export DJANGO_SETTINGS_MODULE=myproject.settings
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run database migrations
echo "Running database migrations..."
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Start Gunicorn server
echo "Starting Gunicorn server..."
gunicorn --config gunicorn.conf.py myproject.wsgi:application
