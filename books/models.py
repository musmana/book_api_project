# books/models.py
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=150)
    author = models.CharField(max_length=100)
    published_date = models.DateField()
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title
