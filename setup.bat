@echo off
REM ============================================================================
REM setup.bat — установка проекта «Крылосов.Каталог: Витрина Уфа» (Windows)
REM Что делает:
REM   1. Проверяет наличие Python 3.10+
REM   2. Создаёт виртуальное окружение venv\
REM   3. Устанавливает зависимости из requirements.txt
REM   4. Создаёт .env с дефолтами (если его нет)
REM   5. Создаёт папку assets\
REM   6. Выводит инструкцию по запуску
REM Запуск: двойной клик по setup.bat или "setup.bat" в cmd
REM Кодировка консоли: UTF-8 (см. chcp ниже), чтобы кириллица отображалась верно
REM ============================================================================
chcp 65001 >nul
echo === Установка: Крылосов.Каталог: Витрина Уфа ===

REM --- 1. Проверка Python ------------------------------------------------------
where py >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON_CMD=py -3"
    goto :check_version
)
where python >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON_CMD=python"
    goto :check_version
)
echo ОШИБКА: Python не найден. Установите Python 3.10+ с https://www.python.org/downloads/
echo Не забудьте отметить галочку "Add Python to PATH" при установке.
pause
exit /b 1

:check_version
%PYTHON_CMD% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo ОШИБКА: требуется Python 3.10 или новее. Найдена версия:
    %PYTHON_CMD% --version
    pause
    exit /b 1
)
echo [OK] Найден Python:
%PYTHON_CMD% --version

REM --- 2. Виртуальное окружение -------------------------------------------------
if not exist "venv" (
    echo [...] Создаю виртуальное окружение venv\
    %PYTHON_CMD% -m venv venv
) else (
    echo [OK] Виртуальное окружение venv\ уже существует
)

call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ОШИБКА: не удалось активировать venv.
    pause
    exit /b 1
)

REM --- 3. Зависимости ------------------------------------------------------------
echo [...] Обновляю pip и устанавливаю зависимости из requirements.txt
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ОШИБКА: не удалось установить зависимости.
    echo Для сборки под Android используйте WSL или Linux ^(Buildozer не работает на Windows^).
    pause
    exit /b 1
)

REM --- 4. Файл .env с дефолтами ---------------------------------------------------
if not exist ".env" (
    echo [...] Создаю .env со значениями по умолчанию
    (
        echo # Локальная конфигурация приложения ^(не попадает в Git^)
        echo CONTACT_LINK=https://vk.ru/python_dikrylosov
        echo DEVELOPER_NAME=Дмитрий Крылосов
        echo CITY=Уфа
        echo DEBUG_MODE=false
    ) > .env
) else (
    echo [OK] Файл .env уже существует — оставляю без изменений
)

REM --- 5. Папка assets\ -------------------------------------------------------------
if not exist "assets" mkdir assets
echo [OK] Папка assets\ готова ^(сюда позже положим products.json и картинки^)

REM --- 6. Инструкция -----------------------------------------------------------------
echo.
echo === Установка завершена успешно! ===
echo.
echo Как запустить приложение:
echo   1^) Активируйте окружение:
echo         venv\Scripts\activate
echo   2^) Запустите приложение:
echo         python main.py
echo.
echo Важно: сборка APK через Buildozer на Windows НЕ поддерживается —
echo используйте WSL2 ^(Ubuntu^) или Linux.
echo.
echo Не забудьте указать свою ссылку для связи (ВКонтакте/Telegram) в файле .env ^(CONTACT_LINK^).
pause
