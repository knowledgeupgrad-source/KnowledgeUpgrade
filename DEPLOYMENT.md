# Hostinger VPS Deployment

## Server

- IP: `187.126.112.109`
- Hostname: `srv2187480.hstgr.cloud`
- Frontend/domain: `knowledgeupgrad.com`
- Django: `/var/www/Knowledgeupgrad_django`
- Gunicorn: `127.0.0.1:8000`

## 1. Connect

```bash
ssh -i /Users/dsprogramming/knowledgeupgrad2026 root@187.126.112.109
```

Enter the private-key passphrase directly in the terminal.

## 2. Install software

```bash
apt update
apt upgrade -y
apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx git supervisor certbot python3-certbot-nginx
```

## 3. Create PostgreSQL database

```bash
sudo bash scripts/setup_postgres_vps.sh
```

After the script finishes, `/root/knowledgeupgrad-postgres.env` contains the database credentials.

## 4. DNS

Create these Hostinger DNS records:

```text
A record: @  -> 187.126.112.109
A record: www -> 187.126.112.109
```

## 5. Deploy Django

```bash
cd /var/www
git clone https://github.com/anupama3006/Knowledgeupgrad_django.git
cd Knowledgeupgrad_django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
chmod 600 .env
nano .env
```

Set production values:

```env
DJANGO_SECRET_KEY=generate-a-new-random-secret
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=knowledgeupgrad.com,www.knowledgeupgrad.com
CSRF_TRUSTED_ORIGINS=https://knowledgeupgrad.com,https://www.knowledgeupgrad.com
PG_DB=knowledgeupgrad
PG_USER=knowledgeupgrad_app
PG_PASSWORD=database-password-from-vps-script
PG_HOST=127.0.0.1
PG_PORT=5432
```

Load the environment and initialize Django:

```bash
set -a
source .env
set +a
python manage.py migrate
python manage.py collectstatic --noinput
```

Create the blog-only administrator:

```bash
python manage.py create_blog_admin \
  --username blogadmin \
  --email knowledgeupgrad06@gmail.com \
  --password 'replace-with-a-strong-unique-password'
```

The account receives BlogPost add/change/delete/view permissions only.

## 6. Start Gunicorn

Create `/etc/supervisor/conf.d/knowledgeupgrad.conf`:

```ini
[program:knowledgeupgrad]
command=/var/www/Knowledgeupgrad_django/venv/bin/gunicorn knowledgeupgrad.wsgi:application --config gunicorn.conf.py
directory=/var/www/Knowledgeupgrad_django
autostart=true
autorestart=true
stdout_logfile=/var/log/knowledgeupgrad.out.log
stderr_logfile=/var/log/knowledgeupgrad.err.log
```

Start it:

```bash
supervisorctl reread
supervisorctl update
supervisorctl restart knowledgeupgrad
```

## 7. Configure Nginx and HTTPS

```bash
cp nginx.conf.example /etc/nginx/sites-available/knowledgeupgrad
ln -sf /etc/nginx/sites-available/knowledgeupgrad /etc/nginx/sites-enabled/knowledgeupgrad
nginx -t
systemctl restart nginx
certbot --nginx -d knowledgeupgrad.com -d www.knowledgeupgrad.com
```

## 8. Verify

Open:

```text
https://knowledgeupgrad.com/
https://knowledgeupgrad.com/blog/
https://knowledgeupgrad.com/admin/
```

PostgreSQL verification:

```bash
sudo -u postgres psql knowledgeupgrad
```

```sql
SELECT title, approval_status, is_published, published_at
FROM blog_blogpost
ORDER BY published_at DESC;
```

Public blog pages show only posts with:

- `approval_status = approved`
- `is_published = true`
- `published_at <= now`
