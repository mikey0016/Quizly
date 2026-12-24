from django.test import TestCase
from django.core.management import call_command
from django.utils import timezone
from datetime import timedelta
from .models import QuizAttempt, User, Quiz


class Flow(TestCase):
    def test_flow(self):
        call_command("demo")
        u = User.objects.create_user("tester")
        c = self.client
        for url in ["/", "/login/", "/signup/", "/reset/", "/board/"]:
            self.assertEqual(c.get(url).status_code, 200)
        c.force_login(u)
        self.assertEqual(c.get("/panel/").status_code, 302)
        for repeat in range(2):
            path = f"/start/{Quiz.objects.first().pk}/"
            link = c.post(path).url
            self.assertEqual(c.post(path).url, link)
            a = QuizAttempt.objects.latest("pk")
            for i, item in enumerate(a.items):
                self.assertEqual(c.get(link).status_code, 200)
                if i == 0:
                    a.since = timezone.now() - timedelta(seconds=40)
                    a.save()
                payload = dict(position=i, choice=item["key"])
                c.post(link, payload)
                c.post(link, payload)
            a.refresh_from_db()
            self.assertEqual(a.useranswer_set.count(), 3)
            self.assertEqual(a.useranswer_set.filter(correct=True).count(), 2)
            self.assertEqual(a.xp == 0, repeat == 1)
            self.assertContains(c.get(link), "2 / 3")
        for url in ["/profile/", "/board/", "/"]:
            self.assertEqual(c.get(url).status_code, 200)
        c.force_login(User.objects.create_superuser("owner"))
        self.assertEqual(c.get(link).status_code, 404)
        for kind in ["quiz", "category", "question"]:
            self.assertEqual(c.get("/panel/?type=" + kind + "&edit=1").status_code, 200)

class ExploreProgress(TestCase):
    def setUp(self):
        call_command("demo")
        self.user = User.objects.create_user("player")
        self.quiz = Quiz.objects.filter(published=True).first()
        self.client.force_login(self.user)

    def test_resume_is_private(self):
        link = self.client.post(f"/start/{self.quiz.pk}/").url
        page = self.client.get("/explore/", {"status": "active"})
        self.assertContains(page, "Resume Quiz")
        self.assertContains(page, link)
        self.assertEqual(page.context["count"], 1)
        self.client.force_login(User.objects.create_user("another"))
        self.assertNotContains(self.client.get("/explore/"), "Resume Quiz")
        self.assertEqual(self.client.get("/explore/?status=active").context["count"], 0)

    def test_completed_zero_and_filters(self):
        QuizAttempt.objects.create(user=self.user, quiz=self.quiz, items=[],
                                   seconds=20, finished=timezone.now(), percent=0)
        page = self.client.get("/explore/", {"cat":self.quiz.category_id,
            "level":self.quiz.level,"status":"done","q":self.quiz.name})
        self.assertEqual(page.context["count"], 1)
        self.assertContains(page, "Personal best · 0%")
        self.assertContains(page, "Play Again")
        self.assertNotIn(self.quiz, self.client.get("/explore/?status=new").context["quizzes"])
        self.client.logout()
        self.assertNotContains(self.client.get("/explore/"), "Personal best")
