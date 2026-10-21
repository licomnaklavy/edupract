@echo off
chcp 65001 >nul
cd /d "%~dp0java"

echo [INFO] Сборка Java-проекта (javac)...
if exist out rmdir /s /q out
mkdir out

javac -encoding UTF-8 -d out ^
    src\main\java\ru\mirea\greenhouse\model\*.java ^
    src\main\java\ru\mirea\greenhouse\exception\*.java ^
    src\main\java\ru\mirea\greenhouse\service\*.java ^
    src\main\java\ru\mirea\greenhouse\Main.java ^
    src\main\java\ru\mirea\greenhouse\ManualChecks.java ^
    src\main\java\ru\mirea\greenhouse\Cli.java

if errorlevel 1 (
    echo.
    echo [ERROR] Ошибка компиляции Java. Проверьте код.
    pause
    exit /b 1
)

echo [OK] Компиляция успешна.
echo.
echo [INFO] Запуск Java CLI...
echo.
java -cp out ru.mirea.greenhouse.Cli

if errorlevel 1 (
    echo.
    echo [ERROR] Программа завершилась с ошибкой.
)
pause