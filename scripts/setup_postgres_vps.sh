#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -ne 0 ]]; then
  echo "Run this script with sudo: sudo bash scripts/setup_postgres_vps.sh"
  exit 1
fi

DB_NAME="knowledgeupgrad"
DB_USER="knowledgeupgrad_app"

read -r -s -p "Enter a strong PostgreSQL password for $DB_USER: " DB_PASSWORD
printf '\n'

sudo -u postgres psql <<SQL
CREATE DATABASE ${DB_NAME};
CREATE USER ${DB_USER} WITH PASSWORD '${DB_PASSWORD}';
ALTER DATABASE ${DB_NAME} OWNER TO ${DB_USER};
GRANT ALL PRIVILEGES ON DATABASE ${DB_NAME} TO ${DB_USER};
SQL

sudo -u postgres psql -d "${DB_NAME}" <<'SQL'
GRANT ALL ON SCHEMA public TO knowledgeupgrad_app;
SQL

sudo -u postgres psql -c "ALTER USER knowledgeupgrad_app WITH NOSUPERUSER NOCREATEDB NOCREATEROLE;"

cat > /root/knowledgeupgrad-postgres.env <<EOF
PG_DB=${DB_NAME}
PG_USER=${DB_USER}
PG_PASSWORD=${DB_PASSWORD}
PG_HOST=127.0.0.1
PG_PORT=5432
EOF
chmod 600 /root/knowledgeupgrad-postgres.env

printf '\nPostgreSQL database and application user created.\n'
printf 'Credentials stored at /root/knowledgeupgrad-postgres.env\n'
