# KnowledgeUpgrade

A Django web application for [knowledgeupgrad.com](https://knowledgeupgrad.com) — an AI/ML education and services platform featuring a blog, course pages, and service showcases.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 6.1, Django REST Framework |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Media | Pillow |
| Server | Gunicorn + Nginx |
| Auth | Django built-in + custom `create_blog_admin` command |

---

## Project Structure

```
KnowledgeUpgrade/
├── blog/           # BlogPost model, admin, views
├── core/           # Home, About, Services, Contact, Enrollment, Course pages
├── knowledgeupgrad/ # Django settings, URLs, WSGI
├── templates/      # HTML templates
├── static/         # Source static files (CSS, JS, images)
├── staticfiles/    # Collected static files (collectstatic output)
├── media/          # User-uploaded media
├── manage.py
├── requirements.txt
└── gunicorn.conf.py
```

---

## Local Development

### 1. Clone & create a virtual environment

```bash
git clone https://github.com/anupama3006/Knowledgeupgrad_django.git
cd Knowledgeupgrad_django
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

The app works out of the box with its built-in defaults (SQLite, `DEBUG=true`, insecure dev secret key). No `.env` edits are required for local development.

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

---

## Key URLs

| URL | Description |
|---|---|
| `/` | Home page |
| `/about-us/` | About page |
| `/services/` | Services overview |
| `/contact-us/` | Contact form |
| `/enrollment/` | Course enrollment |
| `/blog/` | Blog listing |
| `/blog/<slug>/` | Blog post detail |
| `/admin/` | Django admin panel |

---

## Blog Administration

Create a blog-only admin account (add/change/delete blog posts, no superuser access):

```bash
python manage.py create_blog_admin \
  --username blogadmin \
  --email you@example.com \
  --password 'a-strong-password'
```

A full superuser can be created the standard way:

```bash
python manage.py createsuperuser
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DJANGO_SECRET_KEY` | insecure dev key | Django secret key |
| `DJANGO_DEBUG` | `true` | Enable debug mode |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated allowed hosts |
| `CSRF_TRUSTED_ORIGINS` | `http://localhost:8000` | Comma-separated trusted origins |
| `PG_DB` | _(unset → SQLite)_ | PostgreSQL database name |
| `PG_USER` | — | PostgreSQL user |
| `PG_PASSWORD` | — | PostgreSQL password |
| `PG_HOST` | `127.0.0.1` | PostgreSQL host |
| `PG_PORT` | `5432` | PostgreSQL port |

---

## Production Deployment

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for the full step-by-step guide covering:

- Hostinger VPS setup
- PostgreSQL database creation
- Gunicorn + Supervisor configuration
- Nginx reverse proxy
- SSL/HTTPS via Certbot

---

## License

Private — all rights reserved.
