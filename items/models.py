from django.db import models
from django.contrib.auth.models import User

class Item(models.Model):
    STATUS_CHOICES = [('lost', 'Lost'), ('found', 'Found')]
    name = models.CharField(max_length=100)
    description = models.TextField()
    date = models.DateField(auto_now_add=True)
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=5, choices=STATUS_CHOICES)
    image = models.ImageField(upload_to='item_images/', blank=True, null=True)
    contact_number = models.CharField(max_length=15, blank=False, null=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} ({self.status})"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username
