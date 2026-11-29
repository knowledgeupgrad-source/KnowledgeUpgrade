#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/var/www/Knowledgeupgrad_django"
DOMAIN="knowledgeupgrad.com"

apt-get update
apt-get install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx git supervisor certbot python3-certbot-nginx

mkdir -p /var/www
if [[ ! -d "$PROJECT_DIR/.git" ]]; then
  git clone https://github.com/anupama3006/Knowledgeupgrad_django.git "$PROJECT_DIR"
fi

cd "$PROJECT_DIR"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Edit $PROJECT_DIR/.env and set production secrets before continuing."
fi

set -a
source .env
set +a

python manage.py migrate
python manage.py collectstatic --noinput

chmod 600 .env

cat > /etc/nginx/sites-available/knowledgeupgrad <<'NGINX'
server {
    listen 80;
    server_name knowledgeupgrad.com www.knowledgeupgrad.com;

    client_max_body_size 10m;

    location /static/ {
        alias /var/www/Knowledgeupgrad_django/staticfiles/;
    }

    location /media/ {
        alias /var/www/Knowledgeupgrad_django/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }
}
NGINX

ln -sf /etc/nginx/sites-available/knowledgeupgrad /etc/nginx/sites-enabled/knowledgeupgrad
nginx -t
systemctl enable nginx
systemctl restart nginx

cat > /etc/supervisor/conf.d/knowledgeupgrad.conf <<SUPERVISOR
[program:knowledgeupgrad]
command=$PROJECT_DIR/venv/bin/gunicorn knowledgeupgrad.wsgi:application --config gunicorn.conf.py
directory=$PROJECT_DIR
autostart=true
autorestart=true
stdout_logfile=/var/log/knowledgeupgrad.out.log
stderr_logfile=/var/log/knowledgeupgrad.err.log
SUPERVISOR

supervisorctl reread
supervisorctl update
supervisorctl restart knowledgeupgrad

certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --redirect --non-interactive --agree-tos

printf '\nDjango deployment setup complete.\n'
