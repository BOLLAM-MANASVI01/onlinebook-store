from django.contrib import admin
from .models import Book, Order


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'price', 'stock')
    search_fields = ('title', 'author', 'category')
    list_filter = ('category',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'quantity', 'status', 'order_date', 'total_price')
    list_filter = ('status',)
    search_fields = ('book__title', 'user__username')
