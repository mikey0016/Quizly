from django.db.models import Sum, Count
from django.utils.timezone import localdate
from datetime import timedelta
from quizzes.models import QuizAttempt, User
from django.shortcuts import render


def board(request):
    today = localdate()
    periods = {
        "Daily": today,
        "Weekly": today - timedelta(days=today.weekday()),
        "Monthly": today.replace(day=1),
        "All Time": None,
    }
    period = request.GET.get("period", "All Time")
    rows = QuizAttempt.objects.exclude(finished=None)
    if periods.get(period):
        rows = rows.filter(finished__date__gte=periods[period])
    order = request.GET.get("order", "xp")
    scores = list(
        rows.values("user_id", "user__username")
        .annotate(points=Sum("xp"), plays=Count("id"))
        .order_by("-plays" if order == "plays" else "-points", "user__username")
    )
    rank = next(
        (i for i, r in enumerate(scores, 1) if r["user_id"] == request.user.pk), None
    )
    top = scores[:10]
    players = (
        User.objects.select_related("userprofile")
        .annotate(total=Sum("quizattempt__xp"))
        .in_bulk([r["user_id"] for r in top])
    )
    for i, r in enumerate(top, 1):
        player = players[r["user_id"]]
        r.update(
            rank=i,
            level=1 + player.total // 100,
            photo=getattr(getattr(player, "userprofile", None), "avatar", None),
        )
    return render(request, "board.html", locals())
