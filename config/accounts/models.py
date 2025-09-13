from django.contrib.auth.models import AbstractUser
from django.db import models
from restaurant.models import Restaurant
import uuid
from django.utils import timezone
from datetime import timedelta

class User(AbstractUser):
    ROLE_CHOICES = (
        ('Owner', 'Owner'),
        ('Manager', 'Manager'),
        ('Chef', 'Chef'),
        ('Barista', 'Barista'),
        ('Server', 'Server'),
    )
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='Server')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

class ShiftCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6, unique=True, default=uuid.uuid4().hex[:6].upper())
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def save(self, *args, **kwargs):
        if not self.pk:  # Only set expires_at for new objects
            self.expires_at = timezone.now() + timedelta(hours=24) # Code valid for 24 hours
        super().save(*args, **kwargs)

    def is_valid(self):
        return timezone.now() < self.expires_at

    def __str__(self):
        return f"Shift Code for {self.user.username}: {self.code}"