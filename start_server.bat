@echo off
REM Start script for production deployment on Windows
echo Starting Django Recommendation API...

REM Set environment variables
set DJANGO_SETTINGS_MODULE=myproject.settings
set PYTHONPATH=%PYTHONPATH%;%CD%

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Install dependencies
echo Installing dependencies...
python -m pip install -r requirements.txt

REM Run database migrations
echo Running database migrations...
python manage.py migrate

REM Collect static files
echo Collecting static files...
python manage.py collectstatic --noinput

REM Start Gunicorn server
echo Starting Gunicorn server...
gunicorn --config gunicorn.conf.py myproject.wsgi:application

pause
