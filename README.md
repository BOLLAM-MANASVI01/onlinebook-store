# 📚 Online Bookstore

A full-stack e-commerce web application built with Django. Users can register,
browse and search books, add them to a cart, and check out. Staff users get
access to a sales analytics dashboard.

## Features

**Customer side**
- Browse books by category
- Search books by title or author
- View book details (price, stock, description)
- Register / login / logout
- Add to cart, remove from cart, checkout (with stock validation)
- View past orders ("My Orders")

**Admin side**
- Manage books and orders via Django Admin (`/admin/`)
- Sales analytics dashboard (`/analytics/`, staff-only): total orders,
  total revenue, top 5 best-selling books

## Tech stack

- Python 3, Django 4.2
- SQLite (default; swappable for Postgres/MySQL in `settings.py`)
- Django templates + plain CSS
- Pillow for image uploads

## Project structure

```
OnlineBookStore/
├── OnlineBookStore/       # project settings, urls
├── bookstore/              # app: models, views, urls, admin, tests
├── templates/               # HTML templates
├── static/                  # CSS
├── media/                   # book cover images
├── seed_data.py              # demo data loader
└── manage.py
```

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
cd OnlineBookStore
python manage.py migrate

# 4. Load demo data (5 books + an admin/demo user)
python manage.py shell < seed_data.py

# 5. Run the dev server
python manage.py runserver
```

Visit http://127.0.0.1:8000/

## Demo accounts (created by seed_data.py)

| Username | Password    | Role                          |
|----------|-------------|--------------------------------|
| admin    | admin12345  | Staff — can view `/analytics/` and `/admin/` |
| demo     | demo12345   | Regular customer               |

> These are demo-only credentials for local evaluation. Never reuse them,
> and set real credentials via `createsuperuser` for any deployed instance.

## Deployment (Render)

This project is ready to deploy on [Render](https://render.com) (free tier)
using the included `Procfile`, `build.sh`, and `runtime.txt`.

1. Push this project to a GitHub repository.
2. On Render: **New → Web Service**, connect your repo.
3. Settings:
   - **Build Command:** `./build.sh`
   - **Start Command:** `cd OnlineBookStore && gunicorn OnlineBookStore.wsgi:application`
4. Add a **PostgreSQL** database on Render (free tier) — Render sets
   `DATABASE_URL` automatically, which `settings.py` picks up.
5. Add environment variables in the Render dashboard:
   - `DJANGO_SECRET_KEY` — any long random string
   - `DJANGO_DEBUG` — `False`
   - `DJANGO_ALLOWED_HOSTS` — `your-app-name.onrender.com`
6. Deploy. After the first deploy, open the Render **Shell** tab and run:
   ```bash
   cd OnlineBookStore
   python manage.py createsuperuser
   python manage.py shell < ../seed_data.py   # optional: load demo books
   ```

Your live URL will be `https://your-app-name.onrender.com`.

## Environment variables (production)

By default the app falls back to safe local dev values. For deployment, set:

- `DJANGO_SECRET_KEY` — a unique secret key
- `DJANGO_DEBUG` — set to `False`
- `DJANGO_ALLOWED_HOSTS` — comma-separated list of allowed hostnames

## Running tests

```bash
python manage.py test
```

Covers model logic (order totals), search filtering, cart/checkout flow,
stock validation, and access control on the analytics view.

## Known limitations / possible next steps

- No payment gateway integration (checkout just finalizes the order record)
- No order cancellation or refund flow
- No pagination on the book list
- No REST API (templates are server-rendered only)
