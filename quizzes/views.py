from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Avg, Count, Max, Q, Sum

from django.http import Http404
from django.utils import timezone
from .models import Quiz, Category, DailyChallenge, QuizAttempt, UserAnswer, User
from achievements.models import Achievement, UserAchievement
from achievements.services import unlock
import math, random


def catalog():
    return (
        Quiz.objects.filter(published=True, question__isnull=False)
        .annotate(
            size=Count("question", distinct=True),
            plays=Count(
                "quizattempt",
                filter=Q(quizattempt__finished__isnull=False),
                distinct=True,
            ),
        )
        .order_by("-plays", "id")
    )


def daily():
    today = timezone.localdate()
    qs = catalog()
    if not qs:
        return
    row, _ = DailyChallenge.objects.get_or_create(
        day=today, defaults={"quiz": qs[today.toordinal() % len(qs)]}
    )
    return next((q for q in qs if q.pk == row.quiz_id), qs[0])


def home(request):
    if request.path == "/about/":
        return render(request, "about.html")
    quizzes = catalog().select_related("category")
    query = request.GET.get("q", "").strip()
    difficulty = request.GET.get("level", "")
    levels = {"Easy": "Oson", "Medium": "O‘rta", "Hard": "Qiyin"}
    if difficulty in levels:
        quizzes = quizzes.filter(difficulty=levels[difficulty])
    if query:
        quizzes = quizzes.filter(
            Q(name__icontains=query)
            | Q(category__name__icontains=query)
            | Q(
                category_id__in=[
                    c.pk
                    for c in Category.objects.all()
                    if query.lower() in c.label.lower()
                ]
            )
        )
    cat = request.GET.get("cat", "")
    if cat.isascii() and cat.isdecimal() and len(cat) <= 18:
        quizzes = quizzes.filter(category_id=int(cat))
    else:
        cat = ""
    status = ""
    if request.user.is_authenticated:
        mine = Q(quizattempt__user=request.user)
        quizzes = quizzes.annotate(
            active_id=Max("quizattempt__pk", filter=mine & Q(quizattempt__finished=None)),
            personal_best=Max("quizattempt__percent", filter=mine & Q(quizattempt__finished__isnull=False)),
        )
        if request.path == "/explore/":
            status = request.GET.get("status", "")
            if status == "active":
                quizzes = quizzes.filter(active_id__isnull=False)
            elif status == "done":
                quizzes = quizzes.filter(personal_best__isnull=False)
            elif status == "new":
                quizzes = quizzes.filter(active_id=None, personal_best=None)
            else:
                status = ""
    challenge = daily()
    done = QuizAttempt.objects.exclude(finished=None)
    progress = (
        done.filter(user=request.user, finished__date=timezone.localdate())
        if request.user.is_authenticated
        else done.none()
    )
    return render(
        request,
        "home.html" if request.path == "/" else "explore.html",
        dict(
            quizzes=quizzes,
            status=status,
            cat=cat,
            query=query,
            levels=levels,
            level=difficulty,
            categories=Category.objects.all(),
            challenge=challenge,
            completed=progress.filter(quiz=challenge).exists(),
            tasks=min(progress.count(), 3),
            avg=done.aggregate(value=Avg("percent"))["value"] or 0,
            users=QuizAttempt.objects.filter(
                started__gte=timezone.now() - timezone.timedelta(days=30)
            )
            .values("user")
            .distinct()
            .count(),
            total=UserAnswer.objects.exclude(choice=None).count(),
            count=quizzes.count(),
        ),
    )


@login_required
@transaction.atomic
def start(request, pk):
    quiz = get_object_or_404(catalog(), pk=pk)
    if request.method != "POST":
        return render(request, "start.html", dict(quiz=quiz))
    items = []
    for q in quiz.question_set.all():
        answers = list(q.answer_set.all())
        random.shuffle(answers)
        if len(answers) != 4 or sum(a.correct for a in answers) != 1:
            raise Http404
        items.append(
            dict(
                id=q.pk,
                text=q.text,
                options=[a.text for a in answers],
                key=next(i for i, a in enumerate(answers) if a.correct),
            )
        )
    a, _ = QuizAttempt.objects.get_or_create(
        user=request.user,
        quiz=quiz,
        finished=None,
        defaults=dict(items=items, seconds=quiz.seconds),
    )
    return redirect("play", a.pk)


@login_required
@transaction.atomic
def play(request, pk):
    User.objects.select_for_update().get(pk=request.user.pk)
    a = get_object_or_404(
        QuizAttempt.objects.select_for_update(), pk=pk, user=request.user
    )
    rows = a.useranswer_set.order_by("position")
    n = len(a.items)
    i = rows.count()
    if a.finished:
        review = []
        for r in rows:
            item = a.items[r.position]
            review.append(
                (
                    item["text"],
                    item["options"][item["key"]],
                    item["options"][r.choice] if r.choice != None else "Timed out",
                    r.correct,
                )
            )
        score = rows.filter(correct=True).count()
        return render(
            request,
            "result.html",
            dict(
                a=a,
                review=review,
                level=1
                + (request.user.quizattempt_set.aggregate(x=Sum("xp"))["x"] or 0)
                // 100,
                badges=request.session.pop("awards_" + str(pk), []),
                score=score,
                wrong=n - score,
                time=rows.aggregate(t=Sum("elapsed"))["t"],
            ),
        )
    item = a.items[i]
    now = timezone.now()
    elapsed = (now - a.since).total_seconds()
    if request.method == "POST":
        if request.POST.get("position") != str(i):
            return redirect("play", pk)
        raw = request.POST.get("choice")
        if elapsed < a.seconds and raw not in ["0", "1", "2", "3"]:
            return redirect("play", pk)
        choice = int(raw) if elapsed < a.seconds else None
        UserAnswer.objects.create(
            attempt=a,
            position=i,
            choice=choice,
            correct=choice == item["key"],
            elapsed=min(math.ceil(elapsed), a.seconds),
        )
        a.since = now
        if i + 1 == n:
            correct = rows.filter(correct=True).count()
            a.percent = correct * 100 / n
            a.finished = now
            history = QuizAttempt.objects.filter(
                user=request.user, finished__isnull=False
            )
            first = not history.filter(
                quiz=a.quiz, finished__date=timezone.localdate()
            ).exists()
            a.xp = (5 + correct * 10 + (15 if a.quiz == daily() else 0)) if first else 0
        a.save()
        if a.finished:
            request.session["awards_" + str(pk)] = unlock(request.user)
        return redirect("play", pk)
    return render(
        request,
        "play.html",
        dict(
            quiz=a.quiz,
            text=item["text"],
            options=item["options"],
            i=i,
            n=n,
            left=max(0, math.ceil(a.seconds - elapsed)),
        ),
    )
