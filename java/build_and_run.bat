@echo off
chcp 65001 >nul
cd /d "%~dp0"

REM --- Проверка JDK ---
where javac >nul 2>nul
if errorlevel 1 (
    echo [ERROR] javac не найден в PATH. Установите JDK 17+.
    exit /b 1
)

echo [INFO] Java:
java -version
echo [INFO] javac:
javac -version
echo.

REM --- Очистка out ---
if exist out rmdir /s /q out
mkdir out

REM --- Компиляция main + ManualChecks ---
echo [INFO] Компиляция...
javac -encoding UTF-8 -d out ^
    src\main\java\ru\mirea\greenhouse\model\*.java ^
    src\main\java\ru\mirea\greenhouse\exception\*.java ^
    src\main\java\ru\mirea\greenhouse\service\*.java ^
    src\main\java\ru\mirea\greenhouse\Main.java ^
    src\main\java\ru\mirea\greenhouse\ManualChecks.java ^
    src\main\java\ru\mirea\greenhouse\Cli.java

if errorlevel 1 (
    echo [ERROR] Компиляция завершилась с ошибкой.
    exit /b 1
)
echo [OK] Компиляция успешна.
echo.

REM --- Демо ---
echo ============ ДЕМО (Main) ============
java -cp out ru.mirea.greenhouse.Main
if errorlevel 1 (
    echo [ERROR] Main завершился с ошибкой.
    exit /b 1
)
echo.

REM --- Ручные проверки ---
echo ============ РУЧНЫЕ ПРОВЕРКИ (ManualChecks) ============
java -cp out ru.mirea.greenhouse.ManualChecks
if errorlevel 1 (
    echo [ERROR] ManualChecks завершился с ошибкой.
    exit /b 1
)
echo.

echo [OK] Готово.
pause