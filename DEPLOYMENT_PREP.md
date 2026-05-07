# Deployment Prep Checklist

Use this checklist before your team deploys the Rotra Logistics backend.

## 1. Set production environment variables
Copy `.env.example` to `.env` and fill in real values.

Required values:
- `SECRET_KEY`
- `DEBUG=False`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`
- `DEFAULT_FROM_EMAIL`
- `SERVER_EMAIL`
- `FAST2SMS_API_KEY`
- `FAST2SMS_ENTITY_ID`
- `FAST2SMS_TEMPLATE_ID`

Optional but recommended:
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`

## 2. Install dependencies

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Verify Django startup

```powershell
.\venv\Scripts\python.exe .\manage.py check
```

## 4. Apply database migrations

```powershell
.\venv\Scripts\python.exe .\manage.py migrate
```

## 5. Collect static files

```powershell
.\venv\Scripts\python.exe .\manage.py collectstatic
```

## 6. Create an admin user

```powershell
.\venv\Scripts\python.exe .\manage.py createsuperuser
```

## 7. Production runtime

Use a production WSGI server such as Gunicorn behind a reverse proxy.

Run separate services for:
- Django web app
- PostgreSQL database
- Redis for Celery
- Celery worker
- Celery beat if scheduled tasks are needed

## 8. Firebase

If push notifications are used, place `firebase-service-account.json` at the project root or update the path in settings.

## 9. Fast2SMS

If OTP features are used, ensure the Fast2SMS credentials are valid and the template/entity IDs match the account configuration.

## 10. Mobile app note

This backend is separate from Play Store release management. If the mobile app points to this backend, update the API base URL in the app and release a new Android bundle only when client code changes.
