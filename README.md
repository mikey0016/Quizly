# Quizly
Windows PowerShell orqali shu papkada ishga tushirish

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe manage.py migrate
    .\.venv\Scripts\python.exe manage.py demo
    .\.venv\Scripts\python.exe manage.py createsuperuser
    .\.venv\Scripts\python.exe manage.py test
    .\.venv\Scripts\python.exe manage.py runserver

http://127.0.0.1:8000/ sahifasida ro‘yxatdan o‘ting. Demo 9 test, 27 savol va migratsiyalar bilan birga 5 nishon yaratadi. Mahalliy bazada demo yuklangan.

Superuser /panel/ orqali kategoriya, test va savollarni yaratadi. Icon maydoniga Lucide nomini kiriting (masalan book-open). Published belgisi yoqilgan, savolli testlar ko‘rinadi. Band kategoriyani o‘chirishdan oldin testlarini boshqa kategoriyaga ko‘chiring. /admin/ orqali kunlik sinov va nishonlarni belgilang. Aks holda kunlik sinov avtomatik tanlanadi.

Bir testning Toshkent vaqti bo‘yicha kundagi ilk natijasi 5 XP va har to‘g‘ri javob uchun 10 XP beradi. Kunlik sinov yana 15 XP beradi. 100 XP bir daraja. Takrorlashlar tarix va testlar soniga kiradi.

Parol tiklash havolasi server konsoliga chiqadi. Ommaviy server uchun SMTP, HTTPS, statik fayllar va media xizmatini sozlang, .env faylida kuchli SECRET_KEY, DEBUG=0 va ALLOWED_HOSTS belgilang. .env va bazani ulashmang. PostgreSQL uchun psycopg[binary] o‘rnating, PGDATABASE, PGHOST, PGUSER, PGPASSWORD muhit qiymatlarini sozlab migrate bajaring. SQLite ma’lumotlarini alohida ko‘chirish kerak.

## Neo-Brutalism versiyasi

/explore/ sahifasida nom yoki kategoriya bo‘yicha qidiring. /dashboard/ tavsiyalarni, /profile/ avatar, bio, username va tarixni, /board/ esa Toshkent vaqtidagi kun, hafta, oy va barcha davr reytingini ko‘rsatadi. Active Players oxirgi 30 kunda test boshlaganlar soni. Questions Answered tanlangan javoblarni hisoblaydi. Foiz tugatilgan testlarning o‘rtacha natijasi.

Birinchi, beshinchi va o‘ninchi test, mukammal natija va 7 kunlik ketma-ketlik uchun jami 5 nishon bor. /panel/ orqali oddiy foydalanuvchini faollashtirish va bloklash mumkin. Urinishlar mavjud bo‘lgan testlar Archive orqali yashiriladi. Urinishsiz testni Delete butunlay o‘chiradi.

Bootstrap, Lucide, Chart.js, Archivo Black va Space Grotesk lokal static papkasidan yuklanadi. Node.js talab qilinmaydi. Yangi muhitga ko‘chirishda .env.example nusxasini .env deb saqlab, SECRET_KEY qiymatini yarating. Parolni tiklash havolalari uchun barqaror kalit kerak.

