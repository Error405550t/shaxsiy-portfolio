# Rasmni matnga aylantiruvchi Telegram bot

Bot rasm yuborilganda undagi yozuvni Tesseract OCR yordamida ajratib, chatga qaytaradi.

## 1. Tesseract OCR o‘rnatish

Python paketidan tashqari kompyuterga Tesseract dasturi va til ma’lumotlari kerak.

- **Windows:** Tesseract OCR dasturini o‘rnating. O‘rnatishda inglizcha (`eng`) va ruscha (`rus`) til ma’lumotlarini tanlang, so‘ng `tesseract.exe` PATH-дa borligini tekshiring. Odatdagi yo‘l: `C:\Program Files\Tesseract-OCR\tesseract.exe`.
- **Ubuntu/Debian:** `sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-rus`
- **macOS:** `brew install tesseract tesseract-lang`

## 2. Python muhitini sozlash

PowerShell’da ushbu papkada:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` faylini ochib `TELEGRAM_BOT_TOKEN` qiymatini BotFather bergan token bilan almashtiring. Tokenni hech kimga yubormang va ommaviy joyga joylamang.

## 3. Botni ishga tushirish

```powershell
python bot.py
```

Telegram’da botni ochib `/start` yuboring, keyin rasm jo‘nating. Bot kompyuteringizda ishlayotgan paytda javob beradi.

## OCR tillari

Standart sozlama `eng+rus`. O‘zbekcha lotin yozuvi ko‘pincha inglizcha model bilan ham o‘qiladi. Agar Tesseract uchun o‘zbek tili (`uzb`) ma’lumot faylini alohida o‘rnatgan bo‘lsangiz, `.env` ichida `OCR_LANG=eng+rus+uzb` deb belgilang.
