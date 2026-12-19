"""Telegram kino bot: katalog, qidiruv va admin boshqaruvi."""
import json
import os
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load_settings():
    path = BASE / '.env'
    if path.exists():
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ.setdefault(key.strip(), value.strip())


load_settings()
TOKEN = os.getenv('BOT_TOKEN', '')
ADMIN = os.getenv('ADMIN_ID', '0')
CHANNEL = os.getenv('CHANNEL_ID', '')
DB = BASE / os.getenv('DB_PATH', 'data/kino.db')


def api(method, **params):
    request = urllib.request.Request(
        f'https://api.telegram.org/bot{TOKEN}/{method}',
        data=json.dumps(params).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.load(response)
    except (OSError, ValueError, urllib.error.URLError):
        raise RuntimeError('Telegram bilan aloqa amalga oshmadi.') from None
    if not result.get('ok'):
        raise RuntimeError('Telegram so‘rovni bajarmadi.')
    return result.get('result')


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute('''CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
        year TEXT, genre TEXT, description TEXT, link TEXT)''')
    return con


def send(chat, text, keyboard=None):
    args = {'chat_id': chat, 'text': text}
    if keyboard:
        args['reply_markup'] = {'inline_keyboard': keyboard}
    api('sendMessage', **args)


def movie_text(row):
    return (f"🎬 {row['title']} ({row['year'] or '—'})\n"
            f"🎭 Janr: {row['genre'] or '—'}\n\n{row['description'] or ''}")


def show_movie(chat, movie_id):
    with connect() as con:
        row = con.execute('SELECT * FROM movies WHERE id = ?', (movie_id,)).fetchone()
    if not row:
        send(chat, 'Kino topilmadi.')
        return
    buttons = [[{'text': 'Kinoni ochish', 'url': row['link']}]] if row['link'] else None
    send(chat, movie_text(row), buttons)


def catalog(chat, query=''):
    with connect() as con:
        rows = con.execute('SELECT id, title FROM movies WHERE title LIKE ? ORDER BY id DESC LIMIT 30',
                           (f'%{query}%',)).fetchall()
    if not rows:
        send(chat, 'Kino topilmadi. Katalog hozircha bo‘sh bo‘lishi mumkin.')
        return
    buttons = [[{'text': row['title'][:60], 'callback_data': f"movie:{row['id']}"}] for row in rows]
    send(chat, '🎞 Kinoni tanlang', buttons)


HELP = ('🎬 Telegram kino bot\n\n'
        '/catalog — kinolar ro‘yxati\n/search nom — kino qidirish\n'
        '/help — yordam\n\nAdmin uchun:\n'
        '/add nom | yil | janr | tavsif | https://manzil\n'
        '/publish ID — kinoni kanalga chiqarish')


def handle(update):
    cb = update.get('callback_query')
    if cb:
        api('answerCallbackQuery', callback_query_id=cb['id'])
        data = cb.get('data', '')
        if data.startswith('movie:') and data[6:].isdigit() and cb.get('message'):
            show_movie(cb['message']['chat']['id'], int(data[6:]))
        return
    msg = update.get('message', {})
    if 'text' not in msg:
        return
    chat = msg['chat']['id']
    user = str(msg.get('from', {}).get('id', ''))
    command, _, arg = msg['text'].partition(' ')
    command = command.split('@')[0].lower()
    arg = arg.strip()
    if command == '/start':
        send(chat, '🍿 Kino botga xush kelibsiz!\n/catalog — kinolar\n/search nom — qidirish\n/help — yordam')
    elif command == '/help':
        send(chat, HELP)
    elif command == '/catalog':
        catalog(chat)
    elif command == '/search':
        catalog(chat, arg) if arg else send(chat, 'Masalan: /search Interstellar')
    elif command in ('/add', '/publish'):
        if ADMIN == '0' or user != ADMIN or msg['chat'].get('type') != 'private':
            send(chat, 'Bu buyruq faqat admin uchun.')
            return
        if command == '/add':
            parts = [part.strip() for part in arg.split('|')]
            if len(parts) != 5 or not parts[0] or not parts[4].startswith(('https://', 'http://')):
                send(chat, 'Format: /add nom | yil | janr | tavsif | https://manzil')
                return
            if any(len(part) > 700 for part in parts):
                send(chat, 'Maydonlar juda uzun.')
                return
            with connect() as con:
                cur = con.execute('INSERT INTO movies(title,year,genre,description,link) VALUES(?,?,?,?,?)', parts)
                movie_id = cur.lastrowid
            send(chat, f'✅ Kino qo‘shildi. ID: {movie_id}')
        else:
            if not CHANNEL or not arg.isdigit():
                send(chat, 'CHANNEL_ID ni sozlang va /publish ID yozing.')
                return
            show_movie(CHANNEL, int(arg))
            send(chat, 'Kanalga yuborish yakunlandi.')


def main():
    if not TOKEN or TOKEN == 'MAXFIY_BOT_TOKEN':
        print('Avval .env fayliga BOT_TOKEN qiymatini yozing.')
        return
    with connect():
        pass
    print('Kino bot ishga tushdi. To‘xtatish uchun Ctrl+C.')
    offset = 0
    while True:
        try:
            updates = api('getUpdates', offset=offset, timeout=30,
                          allowed_updates=['message', 'callback_query'])
            for update in updates:
                try:
                    handle(update)
                except RuntimeError:
                    print('Xabarni yuborishda xato yuz berdi.')
                offset = update['update_id'] + 1
        except RuntimeError:
            print('Telegram bilan aloqa xatosi. Qayta urinilmoqda.')
            time.sleep(5)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nBot to‘xtatildi.')
