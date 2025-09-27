# Django + Supabase Integration

This project demonstrates how to integrate Django with Supabase for backend services.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the root directory with your Supabase credentials:
```
SUPABASE_URL=https://byeefyogeusvnophzoph.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
```

3. Run migrations:
```bash
python manage.py migrate
```

4. Start the development server:
```bash
python manage.py runserver
```

5. Visit `http://127.0.0.1:8000/` to see the application.

## Features

- Django web framework
- Supabase integration for database and storage
- Environment variable configuration
- Test endpoints to verify Supabase connection
- Modern web interface

## API Endpoints

- `/` - Home page with Supabase test interface
- `/test-supabase/` - Test Supabase connection
- `/supabase-data/` - Example Supabase data endpoint

## Project Structure

```
myproject/
├── manage.py
├── requirements.txt
├── .env (create this file)
├── myproject/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── myapp/
    ├── __init__.py
    ├── apps.py
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── admin.py
    └── templates/
        └── myapp/
            └── home.html
```
