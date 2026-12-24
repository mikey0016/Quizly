from django.db import migrations


def seed(apps, schema_editor):
    Badge = apps.get_model("achievements", "Achievement")
    Quiz = apps.get_model("quizzes", "Quiz")
    for old, name, count in [
        ("Birinchi qadam", "First Quiz", 1),
        ("Izlanuvchi", "Quiz Master", 5),
        ("Bilimdon", "10 Quizzes Completed", 10),
        ("", "Perfect Score", 1),
        ("", "7 Day Streak", 7),
    ]:
        if old:
            Badge.objects.filter(name=old).update(name=name)
        Badge.objects.get_or_create(name=name, defaults={"count": count})
    for title in ["Tezkor hisob", "Dunyo poytaxtlari", "Sonli ketma-ketlik"]:
        Quiz.objects.filter(name=title, difficulty="Oson").update(difficulty="O‘rta")
    for title in ["English vocabulary", "Fizik kattaliklar", "Bilimlar aralashmasi"]:
        Quiz.objects.filter(name=title, difficulty="Oson").update(difficulty="Qiyin")


class Migration(migrations.Migration):
    dependencies = [("achievements", "0001_initial"), ("quizzes", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
