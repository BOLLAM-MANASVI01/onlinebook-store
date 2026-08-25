from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Book, Order


class BookModelTests(TestCase):
    def test_book_str_returns_title(self):
        book = Book.objects.create(
            title="Test Book", author="Author", price=Decimal("100.00"),
            description="desc", category="Fiction", stock=5,
        )
        self.assertEqual(str(book), "Test Book")


class OrderModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("alice", password="pass12345")
        self.book = Book.objects.create(
            title="Order Book", author="Author", price=Decimal("50.00"),
            description="desc", category="Fiction", stock=10,
        )

    def test_total_price_calculation(self):
        order = Order.objects.create(user=self.user, book=self.book, quantity=3)
        self.assertEqual(order.total_price(), Decimal("150.00"))


class ViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("bob", password="pass12345")
        self.staff = User.objects.create_user("staffuser", password="pass12345", is_staff=True)
        self.book = Book.objects.create(
            title="View Book", author="Author", price=Decimal("20.00"),
            description="desc", category="Programming", stock=5,
        )

    def test_index_lists_books(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "View Book")

    def test_index_search_filters_results(self):
        response = self.client.get(reverse('index'), {'q': 'nonexistent'})
        self.assertNotContains(response, "View Book")

    def test_add_to_cart_requires_login(self):
        response = self.client.post(reverse('add_to_cart', args=[self.book.id]), {'quantity': 1})
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_add_to_cart_creates_order(self):
        self.client.login(username="bob", password="pass12345")
        self.client.post(reverse('add_to_cart', args=[self.book.id]), {'quantity': 2})
        self.assertEqual(Order.objects.filter(user=self.user, status='cart').count(), 1)

    def test_add_to_cart_rejects_over_stock(self):
        self.client.login(username="bob", password="pass12345")
        self.client.post(reverse('add_to_cart', args=[self.book.id]), {'quantity': 999})
        self.assertEqual(Order.objects.filter(user=self.user, status='cart').count(), 0)

    def test_checkout_reduces_stock_and_marks_placed(self):
        self.client.login(username="bob", password="pass12345")
        self.client.post(reverse('add_to_cart', args=[self.book.id]), {'quantity': 2})
        self.client.post(reverse('checkout'))
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 3)
        self.assertEqual(Order.objects.filter(user=self.user, status='placed').count(), 1)

    def test_analytics_blocked_for_non_staff(self):
        self.client.login(username="bob", password="pass12345")
        response = self.client.get(reverse('analytics'))
        self.assertRedirects(response, reverse('index'))

    def test_analytics_allowed_for_staff(self):
        self.client.login(username="staffuser", password="pass12345")
        response = self.client.get(reverse('analytics'))
        self.assertEqual(response.status_code, 200)
