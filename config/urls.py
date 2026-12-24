from django.urls import path
from django.contrib import admin
from django.contrib.auth import views as auth
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import signup, profile
from quizzes.views import home, start, play
from dashboard.views import panel
from leaderboard.views import board


class QuizlyLogin(auth.LoginView):
    template_name = "form.html"
    extra_context = {"title": "Login"}

    def get_success_url(self):
        if self.request.user.is_superuser:
            return "/panel/"
        target = self.get_redirect_url()
        if target.startswith(("/panel", "/admin")):
            return "/dashboard/"
        return target or "/dashboard/"


def page(view, title, **kwargs):
    return view.as_view(
        template_name="form.html", extra_context={"title": title}, **kwargs
    )


urlpatterns = [
    path("", home),
    path("explore/", home),
    path("about/", home),
    path("dashboard/", profile),
    path("admin/", admin.site.urls),
    path("panel/", panel),
    path("signup/", signup),
    path("profile/", profile),
    path("board/", board),
    path("start/<int:pk>/", start),
    path("play/<int:pk>/", play, name="play"),
    path("login/", QuizlyLogin.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view()),
    path(
        "reset/",
        page(
            auth.PasswordResetView, "Parolni tiklash", email_template_name="email.txt"
        ),
    ),
    path(
        "sent/",
        page(
            auth.PasswordResetDoneView,
            "Email manzili ro‘yxatda bo‘lsa, havola yuborildi",
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        page(auth.PasswordResetConfirmView, "Yangi parol"),
        name="password_reset_confirm",
    ),
    path(
        "ready/",
        page(auth.PasswordResetCompleteView, "Parol yangilandi"),
        name="password_reset_complete",
    ),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
