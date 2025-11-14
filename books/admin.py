# books/admin.py
from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'published_date')
    list_filter = ('published_date', 'author')
    search_fields = ('title', 'author')
    ordering = ('-published_date',)
