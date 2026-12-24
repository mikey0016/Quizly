from collections import Counter
from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.contrib.auth.decorators import user_passes_test
from quizzes.models import (
    Category,
    Quiz,
    Question,
    Answer,
    User,
    QuizAttempt,
    UserAnswer,
)


class Editor(forms.ModelForm):
    for i in range(4):
        locals()["option" + str(i)] = forms.CharField(label="ABCD"[i], max_length=250)
    key = forms.TypedChoiceField(
        label="To‘g‘ri javob", choices=list(enumerate("ABCD")), coerce=int
    )

    class Meta:
        model = Question
        fields = ["quiz", "text"]

    def clean(self):
        data = super().clean()
        if len({data.get("option" + str(i)) for i in range(4)}) != 4:
            raise forms.ValidationError("Variantlar farqli bo‘lsin")
        return data


@user_passes_test(lambda u: u.is_active and u.is_superuser)
@transaction.atomic
def panel(request):
    if request.method == "POST" and "toggle" in request.POST:
        target = get_object_or_404(User, pk=request.POST["toggle"], is_superuser=False)
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        return redirect("/panel/?type=users")
    kind = request.GET.get("type", "category")
    if kind not in ("category", "quiz", "question", "users", "results"):
        kind = "category"
    model = {"quiz": Quiz, "question": Question}.get(kind, Category)
    obj = (
        get_object_or_404(model, pk=request.GET["edit"])
        if request.GET.get("edit", "").isdigit()
        else None
    )
    initial = {}
    if obj and model == Question:
        for i, a in enumerate(obj.answer_set.order_by("id")):
            initial["option" + str(i)] = a.text
            if a.correct:
                initial["key"] = i
    cls = (
        Editor
        if model == Question
        else forms.modelform_factory(model, fields="__all__")
    )
    form = cls(request.POST or None, instance=obj, initial=initial)
    if (
        request.method == "POST"
        and "delete" in request.POST
        and obj
        and (
            (model == Category and not obj.quiz_set.exists())
            or model == Quiz
            or model == Question
        )
    ):
        if model == Quiz and obj.quizattempt_set.exists():
            obj.published = False
            obj.save()
        else:
            obj.delete()
        return redirect("/panel/?type=" + kind)
    if form.is_valid():
        row = form.save()
        if model == Question:
            row.answer_set.all().delete()
            for i in range(4):
                Answer.objects.create(
                    question=row,
                    text=form.cleaned_data["option" + str(i)],
                    correct=i == form.cleaned_data["key"],
                )
        return redirect("/panel/?type=" + kind)
    errors = Counter(
        r.attempt.items[r.position]["text"]
        for r in UserAnswer.objects.filter(correct=False).select_related("attempt")
    )
    return render(
        request,
        "panel.html",
        dict(
            kind=kind,
            chart=[
                Quiz.objects.count(),
                Question.objects.count(),
                User.objects.count(),
                QuizAttempt.objects.exclude(finished=None).count(),
            ],
            obj=obj,
            form=form,
            items=model.objects.order_by("-pk"),
            tabs=[("category","Categories","folder"),("quiz","Quizzes","layers"),("question","Questions","circle-help"),("users","Users","users"),("results","Results","chart-column")],
            users=User.objects.all(),
            results=QuizAttempt.objects.select_related("user","quiz").exclude(finished=None).order_by("-finished"),
            errors=errors.most_common(10),
            peak=max(errors.values(), default=1),
        ),
    )
