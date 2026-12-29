@echo off
chcp 65001 >nul
title Expense Bot
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [ОШИБКА] Не найден venv. Создай: python -m venv venv
    echo затем: venv\Scripts\pip.exe install -r requirements.txt
    pause
    exit /b 1
)
if not exist ".env" (
    echo [ОШИБКА] Нет файла .env с BOT_TOKEN
    pause
    exit /b 1
)
venv\Scripts\python.exe -c "import sqlalchemy, uvicorn, fastapi" 2>nul
if errorlevel 1 (
    echo Зависимости не найдены, ставлю...
    venv\Scripts\python.exe -m pip install -r requirements.txt
)

echo Запускаю бота... Окно не закрывай - бот жив, пока оно открыто.
venv\Scripts\python.exe bot.py

echo.
echo Бот остановился, код %errorlevel%. Текст ошибки выше - сохрани его.
pause