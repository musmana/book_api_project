# books/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404

from .models import Book
from .serializers import BookSerializer

# Optional: custom throttle class that uses the 'user' scope.
# In settings.py you should set:
# REST_FRAMEWORK = {
#     'DEFAULT_THROTTLE_RATES': {'user': '5/minute'}
# }
class StandardUserThrottle(UserRateThrottle):
    scope = 'user'


# -------------------------
# URL Path versioning views
# -------------------------
# These are explicit endpoints for /v1/books/ and /v2/books/
# They each return a different response structure so tests can assert the correct version.

class BookListV1(APIView):
    """
    Version 1: simple list with version flag
    Accessible at /v1/books/
    """
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [StandardUserThrottle]

    def get(self, request, format=None):
        books = Book.objects.all()
        serializer = BookSerializer(books, many=True)
        return Response({
            "version": "v1",
            "books": serializer.data
        }, status=status.HTTP_200_OK)


class BookListV2(APIView):
    """
    Version 2: improved response; includes total_books and results
    Accessible at /v2/books/
    """
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [StandardUserThrottle]

    def get(self, request, format=None):
        qs = Book.objects.all()
        serializer = BookSerializer(qs, many=True)
        return Response({
            "version": "v2",
            "total_books": qs.count(),
            "results": serializer.data
        }, status=status.HTTP_200_OK)


# ------------------------------------------------
# Version-aware view (works with DRF versioning)
# ------------------------------------------------
# This single view reads request.version. It works when you set DRF's
# DEFAULT_VERSIONING_CLASS to QueryParameterVersioning, HeaderVersioning,
# or URLPathVersioning (but when using URLPathVersioning you'd typically use
# separate URL routes for v1/v2 as above).
#
# Example:
# - Query param: GET /books/?version=2
# - Header: X-API-Version: 2
#
class BookListVersioned(APIView):
    """
    A single view that branches logic based on request.version.
    Useful for testing QueryParam or Header versioning.
    Endpoint example: /books/?version=1  OR /books/?version=2
    """
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [StandardUserThrottle]

    def get(self, request, format=None):
        # request.version is set by DRF's versioning system (configured in settings)
        version = request.version or '1'  # default fallback

        qs = Book.objects.all()
        serializer = BookSerializer(qs, many=True)

        if str(version) in ('1', 'v1', 'V1'):
            return Response({
                "version": "v1",
                "books": serializer.data
            }, status=status.HTTP_200_OK)

        # v2 behavior
        if str(version) in ('2', 'v2', 'V2'):
            return Response({
                "version": "v2",
                "count": qs.count(),
                "data": serializer.data
            }, status=status.HTTP_200_OK)

        # If an unsupported version is requested
        return Response({
            "detail": f"Version '{version}' not supported."
        }, status=status.HTTP_404_NOT_FOUND)


# -------------------------
# Detail views (optional)
# -------------------------
class BookDetailV1(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [StandardUserThrottle]

    def get(self, request, pk, format=None):
        book = get_object_or_404(Book, pk=pk)
        serializer = BookSerializer(book)
        return Response({"version": "v1", "book": serializer.data})


class BookDetailV2(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [StandardUserThrottle]

    def get(self, request, pk, format=None):
        book = get_object_or_404(Book, pk=pk)
        serializer = BookSerializer(book)
        return Response({"version": "v2", "result": serializer.data})
