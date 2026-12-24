from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    bio = models.CharField(max_length=240, blank=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
