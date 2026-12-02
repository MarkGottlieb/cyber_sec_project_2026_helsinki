from django.conf import settings
from django.db import models


class Item(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=120)
    location = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    notes = models.TextField(blank=True, max_length=1000)

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name
