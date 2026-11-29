#!/usr/bin/env bash
# =============================================================
#  KnowledgeUpgrad — full VPS deployment bootstrap
#  Run as root on a fresh Ubuntu 22.04 / 24.04 VPS
#  Usage: bash scripts/setup_django_vps.sh
# =============================================================
set -euo pipefail

REPO_URL="https://github.com/knowledgeupgrad-source/KnowledgeUpgrade.git"
PROJECT_DIR="/var/www/KnowledgeUpgrade"
VENV_DIR="$PROJECT_DIR/.venv"
DOMAIN="knowledgeupgrad.com"
SERVICE="knowledgeupgrad"

# ── 1. System packages ────────────────────────────────────────
apt-get update
apt-get install -y \
  python3 python3-pip python3-venv \
  postgresql postgresql-contrib \
  nginx git supervisor \
  certbot python3-certbot-nginx

# ── 2. Clone / update repo ────────────────────────────────────
mkdir -p /var/www
if [[ -d "$PROJECT_DIR/.git" ]]; then
  echo "Repo already exists — pulling latest…"
  git -C "$PROJECT_DIR" pull --ff-only
else
  git clone "$REPO_URL" "$PROJECT_DIR"
fi

# ── 3. Python venv + dependencies ────────────────────────────
python3 -m venv "$VENV_DIR"
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$PROJECT_DIR/requirements.txt"

# ── 4. .env ──────────────────────────────────────────────────
if [[ ! -f "$PROJECT_DIR/.env" ]]; then
  cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env" 2>/dev/null || touch "$PROJECT_DIR/.env"
  echo ""
  echo "⚠  Edit $PROJECT_DIR/.env with production values, then re-run"
  echo "   this script OR continue manually from step 5 onwards."
  exit 0
fi
chmod 600 "$PROJECT_DIR/.env"

# ── 5. Django setup ──────────────────────────────────────────
cd "$PROJECT_DIR"
set -a; source .env; set +a

"$VENV_DIR/bin/python" manage.py migrate --noinput
"$VENV_DIR/bin/python" manage.py collectstatic --noinput

# ── 6. Nginx ─────────────────────────────────────────────────
cat > /etc/nginx/sites-available/${SERVICE} <<NGINX
server {
    listen 80;
    server_name ${DOMAIN} www.${DOMAIN};

    client_max_body_size 10m;

    location /static/ {
        alias ${PROJECT_DIR}/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias ${PROJECT_DIR}/media/;
        expires 7d;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 60s;
    }
}
NGINX

rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/${SERVICE} /etc/nginx/sites-enabled/${SERVICE}
nginx -t
systemctl enable nginx
systemctl restart nginx

# ── 7. Supervisor / Gunicorn ──────────────────────────────────
cat > /etc/supervisor/conf.d/${SERVICE}.conf <<SUPERVISOR
[program:${SERVICE}]
command=${VENV_DIR}/bin/gunicorn knowledgeupgrad.wsgi:application --config gunicorn.conf.py
directory=${PROJECT_DIR}
user=www-data
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stdout_logfile=/var/log/${SERVICE}.out.log
stderr_logfile=/var/log/${SERVICE}.err.log
SUPERVISOR

chown -R www-data:www-data "$PROJECT_DIR"
supervisorctl reread
supervisorctl update
supervisorctl restart ${SERVICE}

# ── 8. SSL (Certbot) ─────────────────────────────────────────
certbot --nginx \
  -d "$DOMAIN" -d "www.$DOMAIN" \
  --redirect --non-interactive --agree-tos \
  -m "$(grep DJANGO_ADMIN_EMAIL .env 2>/dev/null | cut -d= -f2 || echo 'admin@knowledgeupgrad.com')"

echo ""
echo "✅  Deployment complete — https://${DOMAIN}"
