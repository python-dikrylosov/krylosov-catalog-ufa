# -*- coding: utf-8 -*-
"""
Крылосов.Каталог: Витрина Уфа
=============================
Информационное приложение-витрина (каталог товаров) для публикации в RuStore.

ВАЖНО (концепция проекта):
- Приложение НЕ содержит онлайн-оплаты, корзины и встроенных покупок.
- Все сделки происходят ТОЛЬКО при личной встрече в г. Уфа.
- Кнопка «Связаться» открывает внешний Telegram (Android — через jnius,
  ПК — через модуль webbrowser).
- Приложение НЕ собирает и НЕ хранит персональные данные пользователей.

Разработчик: Дмитрий Крылосов (физическое лицо, г. Уфа, РФ)
"""

import os
import webbrowser

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.utils import platform

# Загружаем переменные окружения из файла .env (если он существует).
# На Android python-dotenv не критичен: там значения можно задать
# через buildozer.spec (ENV) — поэтому импорт делаем устойчивым.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # На устройстве .env может отсутствовать — используем дефолты.

# ---------------------------------------------------------------------------
# НАСТРОЙКИ ПРИЛОЖЕНИЯ (переменные среды + значения по умолчанию)
# ---------------------------------------------------------------------------
APP_TITLE = "Крылосов.Каталог: Витрина Уфа"

CONTACT_LINK = os.getenv("CONTACT_LINK", "https://t.me/krylosov")       # обязательная (дефолт — общий контакт)
DEVELOPER_NAME = os.getenv("DEVELOPER_NAME", "Дмитрий Крылосов")        # необязательная
CITY = os.getenv("CITY", "Уфа")                                         # необязательная
DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() in ("1", "true", "yes", "on")  # необязательная

# ---------------------------------------------------------------------------
# ДАННЫЕ КАТАЛОГА
# Пока захардкожены. Позже будут вынесены в assets/products.json.
# Структура позиции: id, category, title, price, description, image (опц.).
#
# ВАЖНО: каталог наполняет ТОЛЬКО разработчик (Дмитрий Крылосов).
# Пользователи ничего не добавляют и не редактируют — приложение
# является чисто информационной витриной.
#
# Разделы (category): например «Юридическое», «Электроника» и т.д.
# ---------------------------------------------------------------------------
PRODUCTS = [
    {
        # Первый товар-услуга: юридическая помощь
        "id": "legal-001",
        "category": "Юридическое",
        "title": "Анализ правонарушения и составление заявления в суд",
        "price": "Договорная",
        "description": "Услуга: правовой анализ ситуации (правонарушения), "
                       "подготовка и составление заявления/иска в суд. "
                       "Работаю лично, г. Уфа. Стоимость и сроки "
                       "согласовываются после разбора ситуации.",
        "image": "",  # путь к картинке или URL (пока не используется в UI)
    },
    {
        # Второй товар: крепёж (детали)
        "id": "detail-001",
        "category": "Детали",
        "title": "Болт М6",
        "price": "Договорная",
        "description": "Крепёжная деталь. Характеристики: резьба М6, "
                       "шаг резьбы 1.5 мм, класс прочности 5.8. "
                       "Осмотр и передача при личной встрече, г. Уфа.",
        "image": "",
    },
    {
        # Третий товар: крепёж (детали)
        "id": "detail-002",
        "category": "Детали",
        "title": "Гайка М6",
        "price": "Договорная",
        "description": "Крепёжная деталь. Характеристики: резьба М6, "
                       "шаг резьбы 1.5 мм. Осмотр и передача при личной "
                       "встрече, г. Уфа.",
        "image": "",
    },
]

# Цвета разделов (если раздела нет в словаре — используется COLOR_CATEGORY)
CATEGORY_COLORS = {
    "Юридическое": (0.45, 0.24, 0.55, 1),  # фиолетовый — юридические услуги
    "Детали": (0.55, 0.42, 0.20, 1),       # бронзово-коричневый — детали/крепёж
}

# ---------------------------------------------------------------------------
# ЦВЕТОВАЯ СХЕМА (простой читаемый стиль «витрины»)
# ---------------------------------------------------------------------------
COLOR_BG = (0.96, 0.96, 0.94, 1)          # фон окна
COLOR_HEADER = (0.13, 0.27, 0.42, 1)      # тёмно-синяя шапка
COLOR_DISCLAIMER = (0.98, 0.93, 0.80, 1)  # кремовый блок-дисклеймер
COLOR_CARD = (1, 1, 1, 1)                 # белая карточка
COLOR_CARD_BORDER = (0.82, 0.82, 0.80, 1)
COLOR_TEXT = (0.12, 0.12, 0.12, 1)        # основной текст
COLOR_PRICE = (0.05, 0.45, 0.20, 1)       # зелёная цена
COLOR_BUTTON = (0.13, 0.47, 0.71, 1)      # кнопка «Связаться»
COLOR_CATEGORY = (0.13, 0.27, 0.42, 1)    # цвет бейджа раздела (по умолчанию)


def open_contact_link(url: str) -> None:
    """
    Открывает ссылку для связи кроссплатформенно:
    - Android: системный Intent (открывается Telegram / браузер),
      вызывается через pyjnius, входящий в состав python-for-android.
    - Desktop (Windows/Linux/macOS): стандартный модуль webbrowser.
    """
    if platform == "android":
        try:
            # jnius доступен только на Android-сборке
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")

            activity = PythonActivity.mActivity
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            activity.startActivity(intent)
        except Exception as exc:  # noqa: BLE001 — показываем ошибку только в отладке
            if DEBUG_MODE:
                print(f"[DEBUG] Не удалось открыть Intent на Android: {exc}")
            # Запасной вариант на случай проблем с jnius
            try:
                webbrowser.open(url)
            except Exception:
                pass
    else:
        # ПК: открываем ссылку в браузере по умолчанию
        webbrowser.open(url)


class ProductCard(BoxLayout):
    """Карточка позиции: раздел, название, цена, описание, кнопка «Связаться»."""

    def __init__(self, product: dict, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None, **kwargs)

        self.product_id = product["id"]
        self.contact_url = CONTACT_LINK

        # Высота карточки подстраивается под содержимое (для ScrollView)
        self.bind(minimum_height=self.setter("height"))

        self.padding = 12   # паддинги карточки
        self.spacing = 6    # расстояние между элементами карточки
        # --- оформляем фон и рамку карточки ---
        with self.canvas.before:
            from kivy.graphics import Color, Rectangle, RoundedRectangle

            self._bg_color = Color(*COLOR_CARD)
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[10], width=1
            )
            self._border_color = Color(*COLOR_CARD_BORDER)
            self._border = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[10], width=1.2,
                mode="line",
            )
        self.bind(pos=self._update_graphics, size=self._update_graphics)

        # Бейдж раздела (например «Юридическое») — если у позиции задан category
        category = (product.get("category") or "").strip()
        if category:
            badge_row = BoxLayout(size_hint_y=None, height=24, spacing=6)
            badge = Label(
                text=f"[size=12][b]{category}[/b]",
                markup=True,
                color=(1, 1, 1, 1),
                bold=True,
                font_size="12sp",
                halign="center",
                valign="middle",
                size_hint=(None, None),
                size=(len(category) * 9 + 24, 24),  # примерная ширина по тексту
            )
            badge_color = CATEGORY_COLORS.get(category, COLOR_CATEGORY)
            with badge.canvas.before:
                badge_bg = Color(*badge_color)
                badge_rect = RoundedRectangle(
                    pos=badge.pos, size=badge.size, radius=[12], width=1
                )
                badge.bind(
                    pos=lambda *_: setattr(badge_rect, "pos", badge.pos),
                    size=lambda *_: setattr(badge_rect, "size", badge.size),
                )
            badge_row.add_widget(badge)
            badge_row.add_widget(Label())  # растягивающийся spacer справа
            self.add_widget(badge_row)

        # Название позиции/товара
        title_lbl = Label(
            text=product["title"],
            bold=True,
            font_size="18sp",
            color=COLOR_TEXT,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        title_lbl.bind(
            texture_size=lambda inst, sz: setattr(inst, "height", sz[1])
        )
        self.add_widget(title_lbl)

        # Цена
        price_lbl = Label(
            text=product["price"],
            bold=True,
            font_size="20sp",
            color=COLOR_PRICE,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        price_lbl.bind(
            texture_size=lambda inst, sz: setattr(inst, "height", sz[1])
        )
        self.add_widget(price_lbl)

        # Описание
        desc_lbl = Label(
            text=product["description"],
            font_size="14sp",
            color=COLOR_TEXT,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        desc_lbl.bind(
            texture_size=lambda inst, sz: setattr(inst, "height", sz[1])
        )
        self.add_widget(desc_lbl)

        # Кнопка «Связаться» — открывает CONTACT_LINK
        btn = Button(
            text="Связаться",
            size_hint_y=None,
            height=48,
            background_color=COLOR_BUTTON,
            color=(1, 1, 1, 1),
            bold=True,
            font_size="16sp",
        )
        btn.bind(on_press=self.on_contact_pressed)
        self.add_widget(btn)

    def _update_graphics(self, *_args):
        """Синхронизирует графические примитивы фона/рамки с размером карточки."""
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
        self._border.pos = self.pos
        self._border.size = self.size

    def on_contact_pressed(self, *_args):
        """Обработчик кнопки «Связаться»: открытие ссылки для личной встречи."""
        url = self.contact_url
        if DEBUG_MODE:
            print(f"[DEBUG] Товар {self.product_id}: открываем контакт {url}")
        open_contact_link(url)


class CatalogApp(App):
    """Главное приложение-витрина."""

    def build(self):
        self.title = APP_TITLE

        # Подгоняем окно под мобильный формат на ПК для наглядности
        if platform != "android":
            Window.size = (420, 760)
            Window.clearcolor = COLOR_BG

        root = BoxLayout(orientation="vertical", padding=0, spacing=0)

        # ---------------- Шапка ----------------
        header = BoxLayout(size_hint_y=None, height=56, padding=[12, 6])
        with header.canvas.before:
            from kivy.graphics import Color, Rectangle
            header_bg_color = Color(*COLOR_HEADER)
            header_rect = Rectangle(pos=header.pos, size=header.size)
            header.bind(
                pos=lambda *_: setattr(header_rect, "pos", header.pos),
                size=lambda *_: setattr(header_rect, "size", header.size),
            )
        header.add_widget(
            Label(
                text=f"[size=20][b]{APP_TITLE}[/b][/size]\n"
                     f"[size=12]Город: {CITY} · Разработчик: {DEVELOPER_NAME}[/size]",
                markup=True,
                color=(1, 1, 1, 1),
                halign="center",
                valign="middle",
            )
        )
        root.add_widget(header)

        # ---------------- Дисклеймер ----------------
        disclaimer = Label(
            text=(
                "[b]Внимание:[/b] это информационная витрина.\n"
                "Онлайн-оплата, корзина и покупка в приложении отсутствуют.\n"
                f"Все сделки — только при личной встрече в г. {CITY}."
            ),
            markup=True,
            font_size="13sp",
            color=(0.35, 0.28, 0.10, 1),
            halign="center",
            valign="middle",
            size_hint_y=None,
            height=64,
            padding=[10, 4],
        )
        with disclaimer.canvas.before:
            disc_bg_color = Color(*COLOR_DISCLAIMER)
            disc_rect = Rectangle(pos=disclaimer.pos, size=disclaimer.size)
            disclaimer.bind(
                pos=lambda *_: setattr(disc_rect, "pos", disclaimer.pos),
                size=lambda *_: setattr(disc_rect, "size", disclaimer.size),
            )
        root.add_widget(disclaimer)

        # ---------------- Прокручиваемый список карточек ----------------
        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        # GridLayout с фиксированной шириной колонки и авторазмером высоты
        grid = GridLayout(
            cols=1,
            spacing=10,
            padding=10,
            size_hint_y=None,
        )
        grid.bind(minimum_height=grid.setter("height"))

        for product in PRODUCTS:
            grid.add_widget(ProductCard(product))

        scroll.add_widget(grid)
        root.add_widget(scroll)

        # ---------------- Подвал ----------------
        footer = Label(
            text=(
                f"© {DEVELOPER_NAME} · {CITY}\n"
                "Приложение не собирает персональные данные"
            ),
            font_size="11sp",
            color=(0.45, 0.45, 0.45, 1),
            halign="center",
            size_hint_y=None,
            height=44,
        )
        root.add_widget(footer)

        return root


if __name__ == "__main__":
    if DEBUG_MODE:
        print("[DEBUG] Режим отладки включён (DEBUG_MODE=true)")
        print(f"[DEBUG] CONTACT_LINK = {CONTACT_LINK}")
    CatalogApp().run()
