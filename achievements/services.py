from datetime import timedelta
from .models import Achievement, UserAchievement


def unlock(user):
    history = user.quizattempt_set.exclude(finished=None)
    days = set(history.dates("finished", "day"))
    perfect = history.filter(percent=100).exists()
    weekly = any(all(d - timedelta(days=i) in days for i in range(1, 7)) for d in days)
    earned = []
    for badge in Achievement.objects.filter(count__lte=history.count()):
        if badge.name == "Perfect Score" and not perfect:
            continue
        if badge.name == "7 Day Streak" and not weekly:
            continue
        if UserAchievement.objects.get_or_create(user=user, badge=badge)[1]:
            earned.append(badge.name)
    return earned
