from django.test import TestCase
from django.core.management import call_command
from quizzes.models import User, Quiz, QuizAttempt
from django.utils import timezone
from datetime import timedelta
from achievements.services import unlock


class Platform(TestCase):
    def setUp(self):
        call_command("demo")
        self.user = User.objects.create_user("testplayer")
        self.client.force_login(self.user)

    def test_discovery(self):
        for level in ["Easy", "Medium", "Hard"]:
            self.assertEqual(
                len(self.client.get("/explore/", {"level": level}).context["quizzes"]),
                3,
            )
        self.assertContains(self.client.get("/explore/?q=physics"), "Fizik kattaliklar")

    def test_profile(self):
        self.client.post("/profile/", {"username": "newname", "bio": "Hello Quizly"})
        self.assertContains(self.client.get("/dashboard/"), "Hello Quizly")
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "newname")

    def test_rewards(self):
        for i in range(10):
            QuizAttempt.objects.create(
                user=self.user,
                quiz=Quiz.objects.first(),
                items=[{}],
                seconds=15,
                finished=timezone.now() - timedelta(days=i),
                xp=15,
                percent=100,
            )
        self.assertEqual(len(unlock(self.user)), 5)
        self.assertFalse(unlock(self.user))
        self.assertContains(self.client.get("/board/?period=Daily"), "15 XP")
        self.assertContains(self.client.get("/board/"), "150 XP")
        self.assertContains(self.client.get("/dashboard/"), "Level 2")

    def test_controls(self):
        self.client.force_login(User.objects.create_superuser("root"))
        self.client.post("/panel/", dict(toggle=self.user.pk))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        quiz = Quiz.objects.first()
        self.client.post(f"/panel/?type=quiz&edit={quiz.pk}", {"delete": ""})
        self.assertFalse(Quiz.objects.filter(pk=quiz.pk).exists())

from django.test import TestCase as LoginTestCase
class PanelLoginTests(LoginTestCase):
    def test_shared_login(self):
        from django.contrib.auth.models import User
        for admin in (False, True):
            name = "owner" if admin else "player"
            User.objects.create_user(username=name, password="test-only", is_superuser=admin, is_staff=admin)
            response = self.client.post("/login/", {"username":name, "password":"test-only"})
            self.assertEqual(response.url, "/panel/" if admin else "/dashboard/")
            for tab in ("category", "quiz", "question", "users", "results"):
                page = self.client.get("/panel/?type=" + tab)
                self.assertEqual(page.status_code, 200 if admin else 302)
                if admin:
                    self.assertContains(page, "filterRows")
            self.client.logout()

