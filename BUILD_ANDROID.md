# Сборка APK из Windows: пошаговые варианты

Buildozer **не работает на Windows нативно** (ему нужны Linux-утилиты, ELF-инструменты
и shell-скрипты). Это ограничение подтверждено и в README проекта Buildozer.
Код приложения (`main.py`) при этом на Windows запускается нормально — для проверки
витрины на ПК достаточно `python main.py`.

Ниже — три рабочих способа получить APK, от самого надёжного к самому простому.

---

## Вариант 1 (рекомендуемый): WSL2 + Ubuntu 22.04/24.04

### Шаг 1. Установить WSL2 (в PowerShell от администратора)
```powershell
wsl --install -d Ubuntu-24.04
```
После установки перезагрузите ПК и придумайте логин/пароль внутри Ubuntu.

### Шаг 2. Зависимости Buildozer (выполнить ВНУТРИ Ubuntu)
```bash
sudo dpkg --add-architecture i386
sudo apt update && sudo apt upgrade -y
sudo apt install -y git zip unzip openjdk-17-python3-pip \
    python3-venv libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
    pkg-config libgl1-mesa-dev libgstreamer1.0-dev gstreamer1.0-plugins-good \
    autoconf libtool cmake zlib1g-dev swig gcc multistrap
```
(Java 17 нужна Android SDK; если ставите отдельно — `sudo apt install openjdk-17-jdk`.)

### Шаг 3. Проект и venv
```bash
git clone <ваш-репозиторий> catalog
cd catalog
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install kivy==2.3.0 python-dotenv buildozer cython==3.0.10
cp .env.example .env   # отредактируйте CONTACT_LINK
```

### Шаг 4. Сборка APK
Конфиг `buildozer.spec` уже лежит в корне проекта — просто:
```bash
buildozer -v android debug
```
Первый запуск долгий (скачивает Android SDK, NDK, компилирует Python — 30–90 минут).
Готовый APK появится в папке `bin/`.

> **Важно про файлы:** работайте с проектом **внутри файловой системы Linux**
> (`~/catalog`), а не в `/mnt/c/...` — иначе сборка деградирует по скорости и
> бывают проблемы с правами. Скопировать проект из Windows в WSL:
> `cp -r /mnt/c/Users/<you>/catalog ~/catalog`

### Отладка на телефоне по Wi-Fi из Windows
APK из `bin/` — обычный файл, он доступен из Windows как `\\wsl$\Ubuntu\home\<user>\catalog\bin\*.apk`.
Скопируйте на телефон и установите (RuStore пока не требует подписи Play — но для
публикации в RuStore нужен будет AAB/подпись, см. `release.keystore` позже).

---

## Вариант 2: Docker-образ (без установки WSL вручную)

Если на Windows уже есть Docker Desktop (с включённым WSL2 backend):
```powershell
docker run --rm -it -v ${PWD}:/home/user/project kivy/buildozer bash
# внутри контейнера:
cd project && buildozer -v android debug
```
Образ `kivy/buildozer` содержит все зависимости. Минус: образ большой (~5+ ГБ)
и первый билд всё равно скачивает SDK/NDK внутрь контейнера (не сохраняется без volume).

---

## Вариант 3: GitHub Actions (CI-сборка, ничего локально не ставим)

Создайте в репозитории файл `.github/workflows/android.yml`:

```yaml
name: Build Android APK
on:
  workflow_dispatch:        # ручной запуск из вкладки Actions
jobs:
  build:
    runs-on: ubuntu-22.04
    steps:
      - uses: actions/checkout@v4
      - name: Зависимости
        run: |
          sudo dpkg --add-architecture i386
          sudo apt update
          sudo apt install -y git zip unzip openjdk-17-python3-pip \
            libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
            pkg-config libgl1-mesa-dev autoconf libtool cmake swig
          pip install --user buildozer cython==3.0.10
      - name: Сборка APK
        run: buildozer -v android debug
      - name: Забрать APK
        uses: actions/upload-artifact@v4
        with:
          name: krylosov-catalog-apk
          path: bin/*.apk
```

Нажимаете Actions → «Build Android APK» → через ~40 минут качаете APK из Artifacts.

---

## Частые проблемы (WSL/Docker)

| Проблема | Решение |
|---|---|
| `Failed to execute 'ndk-build.sh'` | Не хватает `android.ndk = 25b` в spec или битая загрузка NDK — удалите `.buildozer` и пересоберите |
| Сборка «зависает» без ошибок | Скорее всего Buildozer упаковывает `venv/` — проверьте `source.exclude_dirs = venv, ...` (уже настроено в нашем spec) |
| Ошибка Cython / `cython.cstring` | В venv должен быть `cython==3.0.10` (Kivy 2.3.0 не дружит с Cython 0.29.x в новых ppa) |
| Английская раскладка/кириллица в терминале WSL | Не влияет на сборку; шрифт Kivy Roboto поддерживает кириллицу из коробки |
| Нет места | Для первой сборки нужно ~15–20 ГБ свободного места |

## Про публикацию в RuStore
Для подачи в RuStore подойдёт debug- или release-APK, но для обновлений лучше
собрать подписанный релиз: добавьте в `buildozer.spec` секцию `android.release`,
создайте keystore (`keytool -genkeypair ...`) и собирайте `buildozer android release`.
Это сделаем отдельным шагом, когда витрина будет готова к публикации.
