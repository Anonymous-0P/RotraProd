# Rotra Logistics Production Deployment

This guide is for hosting the Django backend on a Hostinger VPS with Gunicorn, Nginx, PostgreSQL, Redis, and HTTPS.

## 1. Server Requirements

Use Ubuntu on the VPS and install the runtime packages:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx postgresql postgresql-contrib redis-server git
```

Optional but recommended for SSL:

```bash
sudo apt install -y certbot python3-certbot-nginx
```

## 2. Project Location

Put the Django project on the VPS, for example:

```bash
cd /var/www
sudo git clone <your-repo-url> rotra_app-main
sudo chown -R $USER:www-data /var/www/rotra_app-main
cd /var/www/rotra_app-main/rotra_logistics
```

The Django folder is the folder that contains `manage.py`.

## 3. Python Environment

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Production `.env`

Create `/var/www/rotra_app-main/rotra_logistics/.env`:

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com,your-vps-ip
CSRF_TRUSTED_ORIGINS=https://your-domain.com,https://www.your-domain.com
CORS_ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com

SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=False
USE_X_FORWARDED_HOST=True
LOG_LEVEL=INFO

DB_NAME=rotra_db
DB_USER=rotra_user
DB_PASSWORD=strong_database_password
DB_HOST=localhost
DB_PORT=5432
DB_CONN_MAX_AGE=60

EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_gmail_app_password
DEFAULT_FROM_EMAIL=your_email@gmail.com
SERVER_EMAIL=your_email@gmail.com
EMAIL_TIMEOUT=20

FAST2SMS_API_KEY=your_fast2sms_api_key
FAST2SMS_ENTITY_ID=your_fast2sms_entity_id
FAST2SMS_TEMPLATE_ID=your_fast2sms_template_id

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

If you are testing before SSL is installed, temporarily set:

```env
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
SECURE_HSTS_SECONDS=0
```

For the Flutter app, use the public HTTPS backend root:

```bash
flutter build apk --release --dart-define=API_IMAGE_URL=https://your-domain.com/
```

Do not add `/api/` to `API_IMAGE_URL`; Flutter adds it automatically.

## 5. PostgreSQL

Create the database and user:

```bash
sudo -u postgres psql
```

Inside PostgreSQL:

```sql
CREATE DATABASE rotra_db;
CREATE USER rotra_user WITH PASSWORD 'strong_database_password';
ALTER ROLE rotra_user SET client_encoding TO 'utf8';
ALTER ROLE rotra_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE rotra_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE rotra_db TO rotra_user;
\q
```

## 6. Django Setup

Run these from `/var/www/rotra_app-main/rotra_logistics` with the virtual environment active:

```bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

Place Firebase credentials here if push notifications are used:

```text
/var/www/rotra_app-main/rotra_logistics/firebase-service-account.json
```

## 7. Gunicorn Test

Test Gunicorn manually:

```bash
source .venv/bin/activate
gunicorn rotra_logistics.wsgi:application --bind 127.0.0.1:8000 --workers 3
```

In another terminal:

```bash
curl http://127.0.0.1:8000/
```

Stop the manual Gunicorn process after the test.

## 8. Gunicorn systemd Service

Create `/etc/systemd/system/rotra-gunicorn.service`:

```ini
[Unit]
Description=Rotra Logistics Django Gunicorn
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/rotra_app-main/rotra_logistics
EnvironmentFile=/var/www/rotra_app-main/rotra_logistics/.env
ExecStart=/var/www/rotra_app-main/rotra_logistics/.venv/bin/gunicorn rotra_logistics.wsgi:application --bind 127.0.0.1:8000 --workers 3 --timeout 120
Restart=always

[Install]
WantedBy=multi-user.target
```

Start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable rotra-gunicorn
sudo systemctl start rotra-gunicorn
sudo systemctl status rotra-gunicorn
```

Logs:

```bash
sudo journalctl -u rotra-gunicorn -f
```

## 9. Nginx

Create `/etc/nginx/sites-available/rotra`:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    client_max_body_size 25M;

    location /static/ {
        alias /var/www/rotra_app-main/rotra_logistics/staticfiles/;
    }

    location /media/ {
        alias /var/www/rotra_app-main/rotra_logistics/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable it:

```bash
sudo ln -s /etc/nginx/sites-available/rotra /etc/nginx/sites-enabled/rotra
sudo nginx -t
sudo systemctl reload nginx
```

## 10. SSL

After DNS points to the VPS, install HTTPS:

```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

Then confirm:

```bash
curl -I https://your-domain.com/
curl -I https://your-domain.com/api/login/
```

## 11. Celery Services

If scheduled load deletion or background tasks are needed, run Celery separately.

Create `/etc/systemd/system/rotra-celery.service`:

```ini
[Unit]
Description=Rotra Logistics Celery Worker
After=network.target redis-server.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/rotra_app-main/rotra_logistics
EnvironmentFile=/var/www/rotra_app-main/rotra_logistics/.env
ExecStart=/var/www/rotra_app-main/rotra_logistics/.venv/bin/celery -A rotra_logistics worker --loglevel=INFO
Restart=always

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/rotra-celery-beat.service`:

```ini
[Unit]
Description=Rotra Logistics Celery Beat
After=network.target redis-server.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/rotra_app-main/rotra_logistics
EnvironmentFile=/var/www/rotra_app-main/rotra_logistics/.env
ExecStart=/var/www/rotra_app-main/rotra_logistics/.venv/bin/celery -A rotra_logistics beat --loglevel=INFO
Restart=always

[Install]
WantedBy=multi-user.target
```

Start them:

```bash
sudo systemctl daemon-reload
sudo systemctl enable rotra-celery rotra-celery-beat
sudo systemctl start rotra-celery rotra-celery-beat
```

## 12. File Permissions

Allow Nginx/Gunicorn to read static files and write uploaded media:

```bash
sudo chown -R www-data:www-data /var/www/rotra_app-main/rotra_logistics/staticfiles
sudo chown -R www-data:www-data /var/www/rotra_app-main/rotra_logistics/media
sudo chmod -R 755 /var/www/rotra_app-main/rotra_logistics/staticfiles
sudo chmod -R 775 /var/www/rotra_app-main/rotra_logistics/media
```

## 13. Deployment Updates

For future code updates:

```bash
cd /var/www/rotra_app-main
git pull
cd rotra_logistics
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart rotra-gunicorn
sudo systemctl restart rotra-celery rotra-celery-beat
sudo systemctl reload nginx
```

## 14. Common Problems

`DisallowedHost`: add your domain and VPS IP to `ALLOWED_HOSTS`.

CSRF errors in admin/forms: add `https://your-domain.com` to `CSRF_TRUSTED_ORIGINS`.

Flutter cannot connect: rebuild with `--dart-define=API_IMAGE_URL=https://your-domain.com/` and make sure the URL ends with `/`.

Images/documents do not load: check that Nginx has the `/media/` alias and that uploaded files are under `MEDIA_ROOT`.

HTTP works but Android release app fails: use HTTPS. The Android app blocks cleartext HTTP in production.

502 Bad Gateway: check Gunicorn with `sudo systemctl status rotra-gunicorn` and `sudo journalctl -u rotra-gunicorn -f`.
