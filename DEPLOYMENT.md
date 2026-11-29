# KnowledgeUpgrad — Hostinger VPS Deployment Guide

## Server Details

| Item | Value |
|---|---|
| Provider | Hostinger VPS |
| IP | `187.126.112.109` |
| Hostname | `srv2187480.hstgr.cloud` |
| VPS User | `knowledgeupgrad` |
| Domain | `knowledgeupgrad.com` |
| Project path | `/var/www/KnowledgeUpgrade` |
| Gunicorn | `127.0.0.1:8000` (internal only) |
| GitHub repo | `https://github.com/knowledgeupgrad-source/KnowledgeUpgrade.git` |

---

## Prerequisites (do these on your local machine first)

### A. Push your code to GitHub

```bash
cd /path/to/KnowledgeUpgrade
git add .
git commit -m "Production-ready build"
git push origin main
```

### B. Point DNS to your VPS

In Hostinger DNS panel, add:

| Type | Name | Value |
|---|---|---|
| A | `@` | `187.126.112.109` |
| A | `www` | `187.126.112.109` |

DNS propagation can take up to 30 minutes. You can verify with:

```bash
nslookup knowledgeupgrad.com
```

---

## Step 1 — Connect to the VPS

```bash
ssh knowledgeupgrad@187.126.112.109
```

Password: `Requirements@1211`

> 💡 **Tip:** Set up SSH key auth after first login to avoid typing the password every time.

---

## Step 2 — Switch to root and install packages

```bash
sudo -i
```

```bash
apt update && apt upgrade -y
apt install -y \
  python3 python3-pip python3-venv \
  postgresql postgresql-contrib \
  nginx git supervisor \
  certbot python3-certbot-nginx
```

---

## Step 3 — Create PostgreSQL database

```bash
bash /root/setup_postgres.sh
```

Or run it manually:

```bash
sudo -u postgres psql <<'SQL'
CREATE DATABASE knowledgeupgrad;
CREATE USER knowledgeupgrad_app WITH PASSWORD 'CHOOSE_A_STRONG_PASSWORD';
ALTER DATABASE knowledgeupgrad OWNER TO knowledgeupgrad_app;
GRANT ALL PRIVILEGES ON DATABASE knowledgeupgrad TO knowledgeupgrad_app;
SQL

sudo -u postgres psql -d knowledgeupgrad -c "GRANT ALL ON SCHEMA public TO knowledgeupgrad_app;"
```

Write down the password — you will need it in Step 5.

---

## Step 4 — Clone the repository

```bash
mkdir -p /var/www
cd /var/www
git clone https://github.com/knowledgeupgrad-source/KnowledgeUpgrade.git
cd KnowledgeUpgrade
```

---

## Step 5 — Create the production `.env` file

```bash
cp .env.example .env
chmod 600 .env
nano .env
```

Fill in every value:

```env
DJANGO_SECRET_KEY=<generate one — see tip below>
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=knowledgeupgrad.com,www.knowledgeupgrad.com
CSRF_TRUSTED_ORIGINS=https://knowledgeupgrad.com,https://www.knowledgeupgrad.com

PG_DB=knowledgeupgrad
PG_USER=knowledgeupgrad_app
PG_PASSWORD=<the password you chose in Step 3>
PG_HOST=127.0.0.1
PG_PORT=5432
```

> **Generate a secret key:**
> ```bash
> python3 -c "import secrets; print(secrets.token_urlsafe(50))"
> ```

---

## Step 6 — Python venv + dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 7 — Django migrate + collectstatic

```bash
set -a; source .env; set +a
python manage.py migrate
python manage.py collectstatic --noinput
```

---

## Step 8 — Create admin user

```bash
python manage.py create_blog_admin \
  --username blogadmin \
  --email knowledgeupgrad06@gmail.com \
  --password 'choose-a-strong-password'
```

Or create a full superuser:

```bash
python manage.py createsuperuser
```

---

## Step 9 — Gunicorn via Supervisor

```bash
cat > /etc/supervisor/conf.d/knowledgeupgrad.conf <<'CONF'
[program:knowledgeupgrad]
command=/var/www/KnowledgeUpgrade/.venv/bin/gunicorn knowledgeupgrad.wsgi:application --config gunicorn.conf.py
directory=/var/www/KnowledgeUpgrade
user=www-data
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stdout_logfile=/var/log/knowledgeupgrad.out.log
stderr_logfile=/var/log/knowledgeupgrad.err.log
CONF
```

```bash
chown -R www-data:www-data /var/www/KnowledgeUpgrade
supervisorctl reread
supervisorctl update
supervisorctl start knowledgeupgrad
supervisorctl status knowledgeupgrad
```

Expected output: `knowledgeupgrad   RUNNING   pid XXXX, uptime 0:00:XX`

---

## Step 10 — Nginx configuration

```bash
cp /var/www/KnowledgeUpgrade/nginx.conf.example \
   /etc/nginx/sites-available/knowledgeupgrad

rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/knowledgeupgrad \
       /etc/nginx/sites-enabled/knowledgeupgrad

nginx -t
systemctl restart nginx
```

Expected output from `nginx -t`: `syntax is ok` and `test is successful`

---

## Step 11 — HTTPS with Certbot

```bash
certbot --nginx \
  -d knowledgeupgrad.com \
  -d www.knowledgeupgrad.com \
  --redirect --non-interactive --agree-tos \
  -m knowledgeupgrad06@gmail.com
```

Certbot will:
1. Obtain a free Let's Encrypt certificate
2. Edit the Nginx config to add `listen 443 ssl`
3. Add an HTTP→HTTPS redirect on port 80

---

## Step 12 — Verify

Open in your browser:

```
https://knowledgeupgrad.com/
https://knowledgeupgrad.com/blog/
https://knowledgeupgrad.com/admin/
```

Check Gunicorn logs if anything is wrong:

```bash
tail -f /var/log/knowledgeupgrad.err.log
```

Check Nginx logs:

```bash
tail -f /var/log/nginx/error.log
```

---

## Updating the site (after future commits)

```bash
# On your local machine
git add .
git commit -m "your message"
git push origin main

# On the VPS (as root)
cd /var/www/KnowledgeUpgrade
git pull --ff-only
source .venv/bin/activate
set -a; source .env; set +a
pip install -r requirements.txt          # if requirements changed
python manage.py migrate                 # if models changed
python manage.py collectstatic --noinput # if static files changed
supervisorctl restart knowledgeupgrad
```

---

## Quick-reference commands

| Task | Command |
|---|---|
| Check app status | `supervisorctl status knowledgeupgrad` |
| Restart app | `supervisorctl restart knowledgeupgrad` |
| View app logs | `tail -f /var/log/knowledgeupgrad.err.log` |
| Reload Nginx | `systemctl reload nginx` |
| View Nginx errors | `tail -f /var/log/nginx/error.log` |
| Renew SSL cert | `certbot renew --dry-run` |
| Django shell | `cd /var/www/KnowledgeUpgrade && source .venv/bin/activate && set -a; source .env; set +a && python manage.py shell` |

---

## Database backup

```bash
sudo -u postgres pg_dump knowledgeupgrad > /root/backup_$(date +%F).sql
```
