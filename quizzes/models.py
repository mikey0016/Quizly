from django.db import models as m
from django.contrib.auth.models import User


class Named(m.Model):
    name = m.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        abstract = True


from django.utils import timezone


class Category(Named):
    @property
    def label(self):
        return dict(
            zip(
                [
                    "Matematika",
                    "Ingliz tili",
                    "Tarix",
                    "Geografiya",
                    "Fizika",
                    "Kimyo",
                    "Umumiy bilimlar",
                    "Mantiqiy savollar",
                ],
                [
                    "Mathematics",
                    "English",
                    "History",
                    "Geography",
                    "Physics",
                    "Chemistry",
                    "General Knowledge",
                    "Logic",
                ],
            )
        ).get(self.name, self.name)

    icon = m.SlugField(default="book-open")


class Quiz(Named):
    @property
    def duration(self):
        return self.size * self.seconds

    @property
    def reward(self):
        return 5 + self.size * 10

    @property
    def level(self):
        return {"Oson": "Easy", "O‘rta": "Medium", "Qiyin": "Hard"}[self.difficulty]

    category = m.ForeignKey(Category, on_delete=m.PROTECT)
    seconds = m.PositiveIntegerField(
        choices=[(i, i) for i in range(15, 31)], default=20
    )
    difficulty = m.CharField(
        max_length=15,
        choices=[(x, x) for x in ["Oson", "O‘rta", "Qiyin"]],
        default="Oson",
    )
    published = m.BooleanField(default=False)


class Question(m.Model):
    quiz = m.ForeignKey(Quiz, on_delete=m.CASCADE)
    text = m.CharField(max_length=500)

    def __str__(self):
        return self.text


class Answer(m.Model):
    question = m.ForeignKey(Question, on_delete=m.CASCADE)
    text = m.CharField(max_length=250)
    correct = m.BooleanField(default=False)


class QuizAttempt(m.Model):
    user = m.ForeignKey(User, on_delete=m.CASCADE)
    quiz = m.ForeignKey(Quiz, on_delete=m.PROTECT)
    items = m.JSONField()
    seconds = m.IntegerField()
    started = m.DateTimeField(default=timezone.now)
    since = m.DateTimeField(default=timezone.now)
    finished = m.DateTimeField(null=True)
    xp = m.IntegerField(default=0)
    percent = m.FloatField(default=0)

    class Meta:
        constraints = [
            m.UniqueConstraint(
                fields=["user", "quiz"], condition=m.Q(finished=None), name="one_active"
            )
        ]


class UserAnswer(m.Model):
    attempt = m.ForeignKey(QuizAttempt, on_delete=m.CASCADE)
    position = m.IntegerField()
    choice = m.IntegerField(null=True)
    correct = m.BooleanField()
    elapsed = m.IntegerField()

    class Meta:
        unique_together = ("attempt", "position")


class DailyChallenge(m.Model):
    day = m.DateField(unique=True)
    quiz = m.ForeignKey(Quiz, on_delete=m.CASCADE)
