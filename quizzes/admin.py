from django.contrib import admin
from .models import DailyChallenge
from achievements.models import Achievement

admin.site.register([DailyChallenge, Achievement])
