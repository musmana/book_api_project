# config/urls.py
from django.contrib import admin
from django.urls import path

from books.views import (
    BookListV1, BookDetailV1,
    BookListV2, BookDetailV2,
    BookListVersioned
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # --- URL Path Versioning ---
    path('v1/books/', BookListV1.as_view(), name="books-v1-list"),
    path('v1/books/<int:pk>/', BookDetailV1.as_view(), name="books-v1-detail"),

    path('v2/books/', BookListV2.as_view(), name="books-v2-list"),
    path('v2/books/<int:pk>/', BookDetailV2.as_view(), name="books-v2-detail"),

    # --- Versioning Based on Query Param / Header ---
    # Example:
    # /books/?version=1
    # /books/?version=2
    # Header: X-API-Version: 2
    path('books/', BookListVersioned.as_view(), name="books-versioned"),
]
