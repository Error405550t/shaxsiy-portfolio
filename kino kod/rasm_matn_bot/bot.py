"""Telegram bot that extracts text from images with Tesseract OCR."""

import logging
import os
from pathlib import Path
from io import BytesIO

import pytesseract
from PIL import Image, ImageOps
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters


logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

load_dotenv(Path(__file__).with_name(".env"), override=True)
TOKEN = os.getenv("8785381168:AAERgtcMjC3OIJeZKNSjC3LSJRTAFnUo1y8")
OCR_LANG = os.getenv("OCR_LANG", "eng+rus")
MAX_IMAGE_BYTES = 15 * 1024 * 1024


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Salom! Rasm yuboring — ichidagi matnni ajratib beraman.\n"
        "Aniqroq natija uchun rasm tiniq va yozuv yaxshi yoritilgan bo‘lsin.\n"
        "Buyruqlar: /start, /help"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Rasmni shu chatga yuboring. Men undagi matnni o‘qib, javob qilib yuboraman.\n"
        "Hozircha inglizcha va ruscha OCR tillari yoqilgan."
    )


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    image_file = message.photo[-1] if message.photo else message.document
    if image_file.file_size and image_file.file_size > MAX_IMAGE_BYTES:
        await message.reply_text("Rasm juda katta. 15 MB dan kichikroq rasm yuboring.")
        return

    status = await message.reply_text("Rasmni o‘qiyapman…")
    try:
        telegram_file = await context.bot.get_file(image_file.file_id)
        image_bytes = BytesIO()
        await telegram_file.download_to_memory(out=image_bytes)
        image_bytes.seek(0)
        image = Image.open(image_bytes)
        image = ImageOps.exif_transpose(image).convert("RGB")
        text = pytesseract.image_to_string(image, lang=OCR_LANG).strip()

        if not text:
            await status.edit_text(
                "Rasm ichidan matn topilmadi. Tiniqroq rasm yuborib ko‘ring."
            )
            return

        # Telegram message limit is 4096 characters; split safely below it.
        chunks = [text[i : i + 4000] for i in range(0, len(text), 4000)]
        await status.edit_text("Rasmdan topilgan matn:")
        for chunk in chunks:
            await message.reply_text(chunk)
    except pytesseract.TesseractNotFoundError:
        logger.exception("Tesseract executable not found")
        await status.edit_text(
            "OCR dasturi (Tesseract) topilmadi. README.md dagi o‘rnatish qadamlarini bajaring."
        )
    except pytesseract.TesseractError:
        logger.exception("Tesseract OCR failed")
        await status.edit_text(
            f"OCR ishlamadi. Kerakli til paketi o‘rnatilganini tekshiring (til: {OCR_LANG})."
        )
    except Exception:
        logger.exception("Could not process image")
        await status.edit_text("Rasmni o‘qishda xatolik yuz berdi. Boshqa rasm yuborib ko‘ring.")


async def handle_non_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Iltimos, rasm yuboring. Matnni rasm ichidan ajrataman.")


def main() -> None:
    if not TOKEN:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN topilmadi. .env.example faylidan .env yarating va tokenni kiriting."
        )

    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(
        MessageHandler(filters.Document.IMAGE, handle_photo)
    )
    application.add_handler(MessageHandler(filters.ALL, handle_non_photo))
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
