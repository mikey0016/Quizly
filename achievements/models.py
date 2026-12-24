from quizzes.models import Named, User, m


class Achievement(Named):
    count = m.PositiveIntegerField()


class UserAchievement(m.Model):
    user = m.ForeignKey(User, on_delete=m.CASCADE)
    badge = m.ForeignKey(Achievement, on_delete=m.CASCADE)

    class Meta:
        unique_together = ("user", "badge")
