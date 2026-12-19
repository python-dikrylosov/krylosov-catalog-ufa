#!/usr/bin/env bash
# =============================================================================
# setup.sh — установка проекта «Крылосов.Каталог: Витрина Уфа» (Linux / macOS)
# Что делает:
#   1. Проверяет наличие Python 3.10+
#   2. Создаёт виртуальное окружение venv/
#   3. Устанавливает зависимости из requirements.txt
#   4. Создаёт .env с дефолтами (если его нет)
#   5. Создаёт папку assets/
#   6. Выводит инструкцию по запуску
# Запуск:  bash setup.sh   (или ./setup.sh после chmod +x)
# =============================================================================
set -e

echo "=== Установка: Крылосов.Каталог: Витрина Уфа ==="

# --- 1. Проверка Python -------------------------------------------------------
PYTHON_BIN=""
for candidate in python3.12 python3.11 python3.10 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        # Проверяем версию >= 3.10
        if "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
            PYTHON_BIN="$candidate"
            break
        fi
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    echo "ОШИБКА: не найден Python 3.10 или новее."
    echo "Установите Python с https://www.python.org/downloads/ и повторите запуск."
    exit 1
fi

echo "[OK] Найден Python: $($PYTHON_BIN --version 2>&1)"

# --- 2. Виртуальное окружение -------------------------------------------------
if [ ! -d "venv" ]; then
    echo "[...] Создаю виртуальное окружение venv/"
    "$PYTHON_BIN" -m venv venv
else
    echo "[OK] Виртуальное окружение venv/ уже существует"
fi

# Активация venv
if [ -f "venv/bin/activate" ]; then
    # shellcheck disable=SC1091
    source venv/bin/activate
else
    echo "ОШИБКА: не удалось активировать venv (venv/bin/activate отсутствует)."
    exit 1
fi

# --- 3. Зависимости ------------------------------------------------------------
echo "[...] Обновляю pip и устанавливаю зависимости из requirements.txt"
pip install --upgrade pip
pip install -r requirements.txt

# --- 4. Файл .env с дефолтами ---------------------------------------------------
if [ ! -f ".env" ]; then
    echo "[...] Создаю .env со значениями по умолчанию"
    cat > .env <<'EOF'
# Локальная конфигурация приложения (не попадает в Git)
CONTACT_LINK=https://vk.ru/python_dikrylosov
DEVELOPER_NAME=Дмитрий Крылосов
CITY=Уфа
DEBUG_MODE=false
EOF
else
    echo "[OK] Файл .env уже существует — оставляю без изменений"
fi

# --- 5. Папка assets/ -------------------------------------------------------------
mkdir -p assets
echo "[OK] Папка assets/ готова (сюда позже положим products.json и картинки)"

# --- 6. Инструкция -----------------------------------------------------------------
echo ""
echo "=== Установка завершена успешно! ==="
echo ""
echo "Как запустить приложение (на ПК):"
echo "  1) Активируйте окружение:"
echo "       source venv/bin/activate        (Linux/macOS)"
echo "  2) Запустите приложение:"
echo "       python main.py"
echo ""
echo "Сборка под Android (только Linux/macOS, нужен Buildozer):"
echo "  buildozer init          # создать buildozer.spec (один раз)"
echo "  buildozer -v android debug"
echo ""
echo "Не забудьте указать свою ссылку для связи (ВКонтакте/Telegram) в файле .env (CONTACT_LINK)."
