from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.messages import get_messages
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum, Q

from .models import Book, Order


def index(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    books = Book.objects.all()
    if query:
        books = books.filter(
            Q(title__icontains=query) | Q(author__icontains=query)
        )
    if category:
        books = books.filter(category__iexact=category)

    categories = Book.objects.values_list('category', flat=True).distinct()

    return render(request, 'index.html', {
        'books': books,
        'categories': categories,
        'query': query,
        'selected_category': category,
    })


def book_details(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'book_detail.html', {'book': book})


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created. Welcome!')
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})


@login_required
def add_to_cart(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity', 1))
        except ValueError:
            quantity = 1

        if quantity < 1:
            messages.error(request, 'Quantity must be at least 1.')
        elif quantity > book.stock:
            messages.error(request, f'Only {book.stock} left in stock.')
        else:
            existing = Order.objects.filter(user=request.user, book=book, status='cart').first()
            if existing:
                existing.quantity += quantity
                existing.save()
            else:
                Order.objects.create(user=request.user, book=book, quantity=quantity, status='cart')
            messages.success(request, f'Added "{book.title}" to your cart.')
        return redirect('cart')
    return redirect('book_details', book_id=book_id)


@login_required
def remove_from_cart(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user, status='cart')
    order.delete()
    messages.info(request, 'Item removed from cart.')
    return redirect('cart')


@login_required
def cart(request):
    orders = Order.objects.filter(user=request.user, status='cart').select_related('book')
    total = sum(order.total_price() for order in orders)
    return render(request, 'cart.html', {'orders': orders, 'total': total})


@login_required
def checkout(request):
    orders = Order.objects.filter(user=request.user, status='cart').select_related('book')

    if not orders.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')

    for order in orders:
        if order.quantity > order.book.stock:
            messages.error(
                request,
                f'Not enough stock for "{order.book.title}" (only {order.book.stock} left).'
            )
            return redirect('cart')

    with transaction.atomic():
        for order in orders:
            book = order.book
            book.stock -= order.quantity
            book.save()
            order.status = 'placed'
            order.save()

    messages.success(request, 'Order placed successfully!')
    return redirect('my_orders')


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user, status='placed').select_related('book').order_by('-order_date')
    return render(request, 'my_orders.html', {'orders': orders})


@login_required
def analytics(request):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to view analytics.')
        return redirect('index')

    placed_orders = Order.objects.filter(status='placed')
    total_sales = placed_orders.count()
    total_revenue = sum(order.total_price() for order in placed_orders)
    top_books = (
        placed_orders.values('book__title')
        .annotate(total_qty=Sum('quantity'))
        .order_by('-total_qty')[:5]
    )
    return render(request, 'analytics.html', {
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'top_books': top_books,
    })
