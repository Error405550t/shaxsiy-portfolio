import asyncio
import logging
import os
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from dotenv import load_dotenv

from database import (
    init_db, add_film, get_film, add_episode, get_episodes,
    add_user, get_stats, list_films, set_vip, is_vip
)

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))

logging.basicConfig(level=logging.INFO)
dp = Dispatcher()


class FilmUpload(StatesGroup):
    video = State()
    code = State()
    title = State()
    quality = State()
    language = State()
    year = State()
    vip = State()


class EpisodeUpload(StatesGroup):
    series_code = State()
    series_title = State()
    season = State()
    episode = State()
    video = State()


def admin_menu():
    kb = ReplyKeyboardBuilder()
    kb.button(text="🎬 Film yuklash")
    kb.button(text="✏️ Film tahrirlash")
    kb.button(text="➕ Serialga qo‘shimcha qism")
    kb.button(text="📊 Statistika")
    kb.button(text="🗃 FILM BAZA")
    kb.button(text="⚙️ Bot sozlamalari")
    kb.adjust(2, 1, 2, 1)
    return kb.as_markup(resize_keyboard=True)


def user_menu():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔎 Kino kodini kiritish")]],
        resize_keyboard=True
    )


def is_admin(message: Message) -> bool:
    return message.from_user and message.from_user.id == ADMIN_ID


async def ask_code(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🎬 Kino yoki serial kodini yuboring:", reply_markup=user_menu())


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await add_user(message.from_user.id)
    if is_admin(message):
        await message.answer(
            "🛠 ADMIN PANEL\n\nXush kelibsiz! Kerakli bo‘limni tanlang.",
            reply_markup=admin_menu()
        )
    else:
        await message.answer(
            "🎬 Premium Movie Bot’ga xush kelibsiz!\n\n"
            "Kerakli film yoki serial kodini yuboring.",
            reply_markup=user_menu()
        )


@dp.message(Command("admin"))
async def admin_command(message: Message):
    if not is_admin(message):
        return
    await message.answer("🛠 ADMIN PANEL", reply_markup=admin_menu())


@dp.message(Command("vip"))
async def vip_command(message: Message):
    if not is_admin(message):
        return
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Foydalanish: /vip TELEGRAM_USER_ID")
        return
    user_id = int(parts[1])
    await set_vip(user_id, True)
    await message.answer(f"✅ {user_id} VIP foydalanuvchi qilindi.")


@dp.message(F.text == "🎬 Film yuklash")
async def upload_film_start(message: Message, state: FSMContext):
    if not is_admin(message):
        return
    await state.clear()
    await state.set_state(FilmUpload.video)
    await message.answer("1/7. Film videosini yoki video faylini yuboring.")


@dp.message(F.text == "➕ Serialga qo‘shimcha qism")
async def add_episode_start(message: Message, state: FSMContext):
    if not is_admin(message):
        return
    await state.clear()
    await state.set_state(EpisodeUpload.series_code)
    await message.answer("Serial uchun yagona kodni yuboring (masalan: S100).")


@dp.message(F.text == "📊 Statistika")
async def stats_handler(message: Message):
    if not is_admin(message):
        return
    stats = await get_stats()
    await message.answer(
        "📊 BOT STATISTIKASI\n\n"
        f"👥 Foydalanuvchilar: {stats['users']}\n"
        f"🎬 Filmlar: {stats['films']}\n"
        f"📺 Serial qismlari: {stats['episodes']}\n"
        f"⭐ VIP foydalanuvchilar: {stats['vip']}"
    )


@dp.message(F.text == "🗃 FILM BAZA")
async def base_handler(message: Message):
    if not is_admin(message):
        return
    rows = await list_films(20)
    if not rows:
        await message.answer("Bazada hozircha film yo‘q.")
        return
    text = "🗃 OXIRGI FILMLAR\n\n"
    for row in rows:
        text += f"• {row['code']} — {row['title']} ({row['year']})\n"
    await message.answer(text)


@dp.message(F.text == "✏️ Film tahrirlash")
async def edit_hint(message: Message):
    if is_admin(message):
        await message.answer(
            "Hozircha filmni kod bilan tekshirish uchun kodini yuboring. "
            "Keyingi versiyada to‘liq tahrirlash oynasini qo‘shamiz."
        )


@dp.message(F.text == "⚙️ Bot sozlamalari")
async def settings_handler(message: Message):
    if is_admin(message):
        await message.answer(
            "⚙️ SOZLAMALAR\n\n"
            f"🗃 Baza kanal ID: {CHANNEL_ID}\n"
            "⭐ VIP berish: /vip TELEGRAM_USER_ID\n"
            "Bot tokeni va kanal sozlamalari .env faylida saqlanadi."
        )


# Film upload flow
@dp.message(FilmUpload.video, F.video | F.document)
async def film_video_received(message: Message, state: FSMContext):
    if message.document and not (
        message.document.mime_type or ""
    ).startswith("video/"):
        await message.answer("Iltimos, video yuboring yoki video fayl tanlang.")
        return
    await state.update_data(source_message_id=message.message_id)
    await state.set_state(FilmUpload.code)
    await message.answer("2/7. Film uchun takrorlanmaydigan kod kiriting.")


@dp.message(FilmUpload.video)
async def film_video_wrong(message: Message):
    await message.answer("Video yuboring. Masalan, MP4 formatidagi film fayli.")


@dp.message(FilmUpload.code)
async def film_code_received(message: Message, state: FSMContext):
    code = (message.text or "").strip()
    if not code or len(code) > 32:
        await message.answer("Kod 1–32 belgidan iborat bo‘lsin.")
        return
    if await get_film(code):
        await message.answer("Bu kod band. Boshqa kod kiriting.")
        return
    await state.update_data(code=code)
    await state.set_state(FilmUpload.title)
    await message.answer("3/7. Film nomini yozing.")


@dp.message(FilmUpload.title)
async def film_title_received(message: Message, state: FSMContext):
    title = (message.text or "").strip()
    if not title:
        await message.answer("Film nomini matn ko‘rinishida yuboring.")
        return
    await state.update_data(title=title)
    await state.set_state(FilmUpload.quality)
    await message.answer("4/7. Sifatini kiriting (masalan: 1080p, 720p).")


@dp.message(FilmUpload.quality)
async def film_quality_received(message: Message, state: FSMContext):
    await state.update_data(quality=(message.text or "Noma’lum").strip())
    await state.set_state(FilmUpload.language)
    await message.answer("5/7. Tilini kiriting (masalan: Uzbek, Rus).")


@dp.message(FilmUpload.language)
async def film_language_received(message: Message, state: FSMContext):
    await state.update_data(language=(message.text or "Noma’lum").strip())
    await state.set_state(FilmUpload.year)
    await message.answer("6/7. Chiqqan yilini kiriting (masalan: 2026).")


@dp.message(FilmUpload.year)
async def film_year_received(message: Message, state: FSMContext, bot: Bot):
    year = (message.text or "").strip()
    if not year.isdigit() or not 1888 <= int(year) <= 2100:
        await message.answer("Yilni to‘g‘ri kiriting. Masalan: 2024.")
        return
    await state.update_data(year=int(year))
    await state.set_state(FilmUpload.vip)
    await message.answer("7/7. Bu VIP filmmi? Ha yoki Yo‘q deb yozing.")


@dp.message(FilmUpload.vip)
async def film_vip_received(message: Message, state: FSMContext, bot: Bot):
    answer = (message.text or "").strip().lower()
    if answer not in ("ha", "yo‘q", "yoq", "yes", "no"):
        await message.answer("Faqat Ha yoki Yo‘q deb javob bering.")
        return
    data = await state.get_data()
    try:
        copied = await bot.copy_message(
            chat_id=CHANNEL_ID,
            from_chat_id=message.chat.id,
            message_id=data["source_message_id"]
        )
        await add_film(
            code=data["code"], title=data["title"], quality=data["quality"],
            language=data["language"], year=data["year"],
            channel_message_id=copied.message_id,
            is_vip=answer in ("ha", "yes")
        )
        await message.answer(
            "✅ FILM BAZAGA SAQLANDI!\n\n"
            f"🎬 Nomi: {data['title']}\n"
            f"🔢 Kodi: {data['code']}\n"
            f"📺 Sifati: {data['quality']}\n"
            f"🌐 Tili: {data['language']}\n"
            f"📅 Yili: {data['year']}",
            reply_markup=admin_menu()
        )
    except Exception as e:
        logging.exception("Filmni bazaga saqlashda xato")
        await message.answer(
            "❌ Saqlash amalga oshmadi. Bot kanalga administrator qilinganini "
            "va CHANNEL_ID to‘g‘ri ekanini tekshiring."
        )
    await state.clear()


# Series episode flow
@dp.message(EpisodeUpload.series_code)
async def series_code_received(message: Message, state: FSMContext):
    code = (message.text or "").strip()
    if not code:
        await message.answer("Serial kodini kiriting.")
        return
    await state.update_data(series_code=code)
    await state.set_state(EpisodeUpload.series_title)
    await message.answer("Serial nomini yozing.")


@dp.message(EpisodeUpload.series_title)
async def series_title_received(message: Message, state: FSMContext):
    await state.update_data(series_title=(message.text or "").strip())
    await state.set_state(EpisodeUpload.season)
    await message.answer("Fasl raqamini kiriting (masalan: 1).")


@dp.message(EpisodeUpload.season)
async def season_received(message: Message, state: FSMContext):
    value = (message.text or "").strip()
    if not value.isdigit() or int(value) < 1:
        await message.answer("Fasl raqami musbat son bo‘lishi kerak.")
        return
    await state.update_data(season=int(value))
    await state.set_state(EpisodeUpload.episode)
    await message.answer("Qism raqamini kiriting (masalan: 3).")


@dp.message(EpisodeUpload.episode)
async def episode_number_received(message: Message, state: FSMContext):
    value = (message.text or "").strip()
    if not value.isdigit() or int(value) < 1:
        await message.answer("Qism raqami musbat son bo‘lishi kerak.")
        return
    await state.update_data(episode=int(value))
    await state.set_state(EpisodeUpload.video)
    await message.answer("Endi serial qismining videosini yuboring.")


@dp.message(EpisodeUpload.video, F.video | F.document)
async def episode_video_received(message: Message, state: FSMContext, bot: Bot):
    if message.document and not (message.document.mime_type or "").startswith("video/"):
        await message.answer("Iltimos, video fayl yuboring.")
        return
    data = await state.get_data()
    try:
        copied = await bot.copy_message(
            chat_id=CHANNEL_ID,
            from_chat_id=message.chat.id,
            message_id=message.message_id
        )
        await add_episode(
            code=data["series_code"], title=data["series_title"],
            season=data["season"], episode=data["episode"],
            channel_message_id=copied.message_id
        )
        await message.answer(
            "✅ SERIAL QISMI BAZAGA SAQLANDI!\n"
            f"📺 {data['series_title']}\n"
            f"🔢 Kod: {data['series_code']}\n"
            f"🎞 {data['season']}-fasl, {data['episode']}-qism",
            reply_markup=admin_menu()
        )
    except Exception:
        logging.exception("Serial qismini saqlashda xato")
        await message.answer("❌ Saqlanmadi. Kanal ruxsatlarini tekshiring.")
    await state.clear()


@dp.message(EpisodeUpload.video)
async def episode_video_wrong(message: Message):
    await message.answer("Serial qismining videosini yuboring.")


# User lookup by code
@dp.message(F.text)
async def lookup_handler(message: Message, bot: Bot):
    text = (message.text or "").strip()
    if text in ("🔎 Kino kodini kiritish",):
        await message.answer("🔢 Kino yoki serial kodini yuboring.")
        return

    film = await get_film(text)
    if film:
        if film["is_vip"] and not await is_vip(message.from_user.id) and not is_admin(message):
            await message.answer("⭐ Bu VIP film. Uni ko‘rish uchun VIP ruxsati kerak.")
            return
        await message.answer(
            f"🎬 {film['title']}\n\n"
            f"🌐 Til: {film['language']}\n"
            f"📺 Sifat: {film['quality']}\n"
            f"📅 Yil: {film['year']}\n"
            f"🔢 Kod: {film['code']}"
        )
        await bot.copy_message(
            chat_id=message.chat.id,
            from_chat_id=CHANNEL_ID,
            message_id=film["channel_message_id"]
        )
        return

    episodes = await get_episodes(text)
    if episodes:
        await message.answer(f"📺 {episodes[0]['title']}\n🔢 Kod: {text}\n")
        for ep in episodes:
            await message.answer(f"🎞 {ep['season']}-fasl, {ep['episode']}-qism")
            await bot.copy_message(
                chat_id=message.chat.id,
                from_chat_id=CHANNEL_ID,
                message_id=ep["channel_message_id"]
            )
        return

    await message.answer("❌ Bunday kod topilmadi. Kodni tekshirib qayta yuboring.")


async def main():
    if not BOT_TOKEN or not ADMIN_ID or not CHANNEL_ID:
        raise RuntimeError(
            ".env faylida BOT_TOKEN, ADMIN_ID va CHANNEL_ID qiymatlarini to‘ldiring."
        )
    await init_db()
    bot = Bot(BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
