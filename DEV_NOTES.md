# Dev Notes (build log)

Original build steps followed while creating this project:

1. `django-admin startproject OnlineBookStore`
2. `cd OnlineBookStore && python manage.py startapp bookstore`
3. Add `bookstore` to `INSTALLED_APPS` in `settings.py`
4. Define models in `bookstore/models.py`, then:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
5. Build views in `bookstore/views.py`, wire up `urls.py`
6. Add templates + static CSS, configure `TEMPLATES`/`STATICFILES_DIRS`
7. Create a superuser locally with `python manage.py createsuperuser`
   (use your own credentials — never commit real credentials to the repo)

See `README.md` for full setup and feature docs.
