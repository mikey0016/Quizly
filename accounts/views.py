from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django import forms
from django.db.models import Avg, Sum
from django.utils.timezone import localdate
from datetime import timedelta
from .models import UserProfile, User


class Signup(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "email"]


from django.contrib.auth.forms import UsernameField


class Photo(forms.ModelForm):
    username = UsernameField(
        max_length=150, validators=User._meta.get_field("username").validators
    )

    def clean_username(self):
        name = self.cleaned_data["username"]
        if (
            User.objects.exclude(pk=self.instance.user_id)
            .filter(username=name)
            .exists()
        ):
            raise forms.ValidationError("Username already taken")
        return name

    def clean_avatar(self):
        photo = self.cleaned_data.get("avatar")
        if photo and hasattr(photo, "content_type"):
            if photo.size > 3000000 or photo.image.format not in (
                "JPEG",
                "PNG",
                "WEBP",
            ):
                raise forms.ValidationError("JPEG, PNG yoki WebP, 3 MB gacha")
            import uuid

            photo.name = uuid.uuid4().hex + "." + photo.image.format.lower()
        return photo

    class Meta:
        model = UserProfile
        fields = ["avatar", "bio"]


def signup(request):
    form = Signup(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("/dashboard/")
    return render(request, "form.html", dict(title="Sign Up", form=form))


@login_required
def profile(request):
    u = request.user
    obj, _ = UserProfile.objects.get_or_create(user=u)
    form = Photo(
        request.POST or None,
        request.FILES or None,
        instance=obj,
        initial={"username": u.username},
    )
    if form.is_valid():
        u.username = form.cleaned_data["username"]
        u.save(update_fields=["username"])
        form.save()
        return redirect("/profile/")
    history = u.quizattempt_set.exclude(finished=None).order_by("-finished")
    stats = history.aggregate(avg=Avg("percent"), xp=Sum("xp"))
    xp = stats["xp"] or 0
    days = set(history.dates("finished", "day"))
    day = localdate()
    if day not in days:
        day -= timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return render(
        request,
        "profile.html",
        dict(
            dashboard=request.path == "/dashboard/",
            progress=xp % 100,
            recommended=recommend(history),
            form=form,
            history=history,
            avg=stats["avg"] or 0,
            xp=xp,
            level=xp // 100 + 1,
            streak=streak,
            photo=obj.avatar,
        ),
    )


def recommend(history):
    from quizzes.views import catalog

    return catalog().exclude(pk__in=history.values("quiz"))[:3] or catalog()[:3]
