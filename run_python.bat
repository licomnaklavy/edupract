@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [INFO] Запуск Python CLI...
echo.

REM Проверяем наличие venv
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" python\cli.py
) else (
    echo [WARNING] Виртуальное окружение не найдено. Используется системный Python.
    python python\cli.py
)

if errorlevel 1 (
    echo.
    echo [ERROR] Программа завершилась с ошибкой.
)
pause