@echo off
cd /d "%~dp0premium_movie_bot"
call "..\.venv\Scripts\activate.bat"
python bot.py
pause