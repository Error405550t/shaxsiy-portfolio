PREMIUM MOVIE BOT — WINDOWS O‘RNATISH YO‘RIQNOMASI
=================================================

MUHIM:
- Bot faqat o‘zingizga tegishli yoki tarqatishga ruxsatingiz bo‘lgan media uchun.
- Bot ishlashi uchun kompyuter yoqilgan va internetga ulangan bo‘lishi kerak.
- Bot tokenini hech kimga yubormang va ommaviy joyga joylamang.

1) PYTHON O‘RNATISH
-------------------
Windows kompyuterga Python 3.11 yoki undan yangi versiyani o‘rnating.
O‘rnatishda "Add Python to PATH" katagini belgilang.

2) BOT OCHISH
-------------
Telegramda @BotFather ga kiring:
- /newbot yuboring
- Bot nomini kiriting
- Username tanlang (oxiri bot bilan tugasin)
- BotFather bergan tokenni saqlang.

3) PRIVATE BAZA KANALI
----------------------
- Telegramda yangi private kanal yarating.
- Botni kanalga administrator qilib qo‘shing.
- Kanalga post yuborish huquqini bering.
- Kanal ID sini aniqlab, .env fayliga yozing.
  Kanal ID odatda -100 bilan boshlanadi.

4) ADMIN ID
-----------
Telegramda @userinfobot kabi ID ko‘rsatuvchi bot orqali o‘z Telegram ID ingizni oling.
Uni .env faylidagi ADMIN_ID qatoriga yozing.

5) SOZLASH
----------
- Shu papkadagi .env.example faylidan nusxa oling.
- Nusxasini .env deb nomlang.
- BOT_TOKEN, ADMIN_ID, CHANNEL_ID qiymatlarini to‘ldiring.
- .env faylini hech kimga yubormang.

6) ISHGA TUSHIRISH
------------------
Papka ichida CMD yoki PowerShell oching va quyidagilarni bajaring:

    py -m venv .venv
    .venv\Scripts\activate
    py -m pip install -r requirements.txt
    py bot.py

Agar "py" buyrug‘i ishlamasa, "python" deb urinib ko‘ring.

7) ISHLATISH
------------
Botga /start yuboring.
Admin akkauntida admin panel chiqadi.
"🎬 Film yuklash" orqali:
video → kod → nom → sifat → til → yil → VIP (Ha/Yo‘q)

Serial uchun:
"➕ Serialga qo‘shimcha qism" → serial kodi → nomi → fasl → qism → video

Foydalanuvchi botga /start yuborib, kino yoki serial kodini kiritadi.

VIP:
Admin botga quyidagini yuborishi mumkin:
    /vip TELEGRAM_USER_ID

CHEKLOVLAR / KEYINGI ISHLAR
---------------------------
Bu birinchi ishlaydigan asosiy versiya:
- Film va serial qismini bazaga joylash hamda kod bilan yuborish bor.
- "Film tahrirlash" hozircha ko‘rsatma xabari; to‘liq tahrirlash keyingi bosqichda.
- Poster, obuna tekshiruvi, kanalga avtomatik post dizayni va ommaviy xabarnoma
  keyingi versiyada qo‘shilishi mumkin.
- Katta videolar uchun Telegram Bot API cheklovlari va fayl hajmini hisobga oling.
