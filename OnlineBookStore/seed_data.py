"""
Run this once after migrations to populate demo data:
    python manage.py shell < seed_data.py

Creates sample books and two demo accounts:
    admin / admin12345   (staff -> can view /analytics/ and Django admin)
    demo  / demo12345    (regular customer)
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'OnlineBookStore.settings')
django.setup()

from django.contrib.auth.models import User
from bookstore.models import Book

books = [
    {
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "price": 799.00,
        "description": "A handbook of agile software craftsmanship.",
        "category": "Programming",
        "stock": 12,
        "image": "books/clean_code.jpg",
    },
    {
        "title": "Python Programming",
        "author": "John Zelle",
        "price": 499.00,
        "description": "An introduction to computer science using Python.",
        "category": "Programming",
        "stock": 20,
        "image": "books/python_programing.jpg",
    },
    {
        "title": "Introduction to Algorithms",
        "author": "Cormen, Leiserson, Rivest, Stein",
        "price": 1299.00,
        "description": "The classic, comprehensive text on algorithms.",
        "category": "Computer Science",
        "stock": 8,
        "image": "books/introduction_to_algorithims.jpg",
    },
    {
        "title": "Deep Learning with Python",
        "author": "Francois Chollet",
        "price": 999.00,
        "description": "A guide to deep learning using Keras.",
        "category": "AI/ML",
        "stock": 15,
        "image": "books/deeplearning_with_python.webp",
    },
    {
        "title": "Django for Professionals",
        "author": "William S. Vincent",
        "price": 899.00,
        "description": "Production-ready Django web applications.",
        "category": "Web Development",
        "stock": 10,
        "image": "books/Django_for_professionals.webp",
    },
]

for data in books:
    Book.objects.get_or_create(title=data["title"], defaults=data)

if not User.objects.filter(username="admin").exists():
    User.objects.create_superuser("admin", "admin@example.com", "admin12345")

if not User.objects.filter(username="demo").exists():
    User.objects.create_user("demo", "demo@example.com", "demo12345")

print("Seed data created: 5 books, 'admin' (staff) and 'demo' users.")
