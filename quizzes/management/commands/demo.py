from django.core.management.base import BaseCommand
from quizzes.models import Category, Quiz, Question, Answer
from achievements.models import Achievement

data = """Informatika|code-xml|Python asoslari|Ro‘yxat turi?|list|dict|str|set|2 ** 3 natijasi?|8|6|9|5|Uzunlikni qaysi funksiya beradi?|len|sum|min|int
Matematika|calculator|Tezkor hisob|81 ning arifmetik kvadrat ildizi?|9|8|7|6|80 ning 15 foizi?|12|15|20|10|3x + 2 = 17. x nechaga teng?|5|6|4|3
Ingliz tili|languages|English vocabulary|“Knowledge” tarjimasi?|Bilim|Yozuv|Kitob|Fan|“Child” ko‘pligi?|Children|Childs|Childes|Child|“Go” fe’lining Past Simple shakli?|Went|Gone|Goes|Going
Tarix|landmark|Tarix sahifalari|Amir Temur qachon tug‘ilgan?|1336|1441|1405|1219|Bobur qayerda tug‘ilgan?|Andijon|Xiva|Toshkent|Termiz|O‘zbekiston mustaqilligi e’lon qilingan yil?|1991|1990|1992|1989
Geografiya|globe|Dunyo poytaxtlari|Yaponiya poytaxti?|Tokio|Seul|Pekin|Osaka|Kanada poytaxti?|Ottava|Toronto|Monreal|Vankuver|Avstraliya poytaxti?|Kanberra|Sidney|Pert|Melburn
Fizika|atom|Fizik kattaliklar|Kuch birligi?|Nyuton|Vatt|Joul|Paskal|Tok kuchi birligi?|Amper|Volt|Om|Farad|Quvvat birligi?|Vatt|Joul|Metr|Nyuton
Kimyo|flask-conical|Kimyoviy belgilar|Oltin belgisi?|Au|Ag|Cu|Fe|Temir belgisi?|Fe|F|Te|Sn|Kislorod belgisi?|O|K|C|H
Mantiqiy savollar|brain|Sonli ketma-ketlik|2, 4, 8, 16, ...?|32|20|24|30|1, 4, 9, 16, ...?|25|20|22|27|1, 1, 2, 3, 5, ...?|8|6|9|10
Umumiy bilimlar|lightbulb|Bilimlar aralashmasi|Eng katta sayyora?|Yupiter|Yer|Mars|Saturn|Bir sutkada necha daqiqa bor?|1440|1200|3600|720|Shaxmat taxtasida nechta katak bor?|64|32|48|80"""


class Command(BaseCommand):
    def handle(self, **options):
        for count, name in [
            (1, "First Quiz"),
            (5, "Quiz Master"),
            (10, "10 Quizzes Completed"),
        ]:
            Achievement.objects.get_or_create(name=name, defaults={"count": count})
        for index, line in enumerate(data.splitlines()):
            name, icon, title, *parts = line.split("|")
            cat, _ = Category.objects.get_or_create(name=name, defaults={"icon": icon})
            quiz, new = Quiz.objects.get_or_create(
                name=title,
                defaults=dict(
                    category=cat,
                    published=True,
                    difficulty=["Oson", "O‘rta", "Qiyin"][index % 3],
                ),
            )
            if new:
                for i in range(0, len(parts), 5):
                    q = Question.objects.create(quiz=quiz, text=parts[i])
                    for j, t in enumerate(parts[i + 1 : i + 5]):
                        Answer.objects.create(question=q, text=t, correct=j == 0)
